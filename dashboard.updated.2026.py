import numpy as np
import panel as pn
import matplotlib.pyplot as plt
import hvplot.pandas
import os, sys
import pandas as pd
from natsort import natsorted
from scipy.stats import shapiro, normaltest, probplot
from statsmodels.stats.diagnostic import normal_ad

pn.extension()

# -----------------------------------
# Inputs
# -----------------------------------

threshold = sys.argv[1]
nchan = sys.argv[2]

path = 'threshold_'+str(threshold)+'/nchan_'+str(nchan)

file_area_NP_path = path+'/Files/Norm_area_method/'
file_peak_NP_path = path+'/Files/Norm_peak_method/'

# -----------------------------------
# Load files
# -----------------------------------

file_area_NP_list = natsorted([file_area_NP_path + f for f in os.listdir(file_area_NP_path) if f.startswith('Norm')])
file_area_Pdiff_list = natsorted([file_area_NP_path + f for f in os.listdir(file_area_NP_path) if f.startswith('Profile')])

file_peak_NP_list = natsorted([file_peak_NP_path + f for f in os.listdir(file_peak_NP_path) if f.startswith('Norm')])
file_peak_Pdiff_list = natsorted([file_peak_NP_path + f for f in os.listdir(file_peak_NP_path) if f.startswith('Profile')])

# -----------------------------------
# Dataframe builders
# -----------------------------------

def create_NP_df(file_list):

    main_dataframe = pd.DataFrame(pd.read_csv(file_list[0]))

    for i in file_list:

        df = pd.read_csv(i).fillna(0)

        col_name = i.split('_')[6].split('.')[0]
        index = next(i for i, char in enumerate(col_name) if char.isdigit())
        numbers = col_name[index:]

        padcol = f'{int(numbers):03}'
        df.columns = [padcol]

        main_dataframe = pd.concat([main_dataframe, df], axis=1)

    main_dataframe.drop(main_dataframe.columns[0], axis=1, inplace=True)
    main_dataframe.sort_index(inplace=True, axis=1)

    return main_dataframe


def create_Pdiff_df(file_list):

    main_dataframe = pd.DataFrame(pd.read_csv(file_list[0]))

    for i in file_list:

        df = pd.read_csv(i).fillna(0)

        col_name = str('subband ') + str(i.split('_')[7]+'-'+str(int(i.split('_')[7])+1))

        parts = col_name.split()
        numbers = parts[1]

        start, end = numbers.split('-')

        pad_range = f'{int(start):03}-{int(end):03}'

        df.columns = [pad_range]

        main_dataframe = pd.concat([main_dataframe, df], axis=1)

    main_dataframe.drop(main_dataframe.columns[0], axis=1, inplace=True)
    main_dataframe.sort_index(inplace=True, axis=1)

    return main_dataframe

# -----------------------------------
# Create DataFrames
# -----------------------------------

normProf_A_df = create_NP_df(file_area_NP_list)
normProf_P_df = create_NP_df(file_peak_NP_list)

Pdiff_A_df = create_Pdiff_df(file_area_Pdiff_list)
Pdiff_P_df = create_Pdiff_df(file_peak_Pdiff_list)

# -----------------------------------
# Interactive DataFrames
# -----------------------------------

iNP_A_df = normProf_A_df.interactive()
iNP_P_df = normProf_P_df.interactive()

ipdiff_A_df = Pdiff_A_df.interactive()
ipdiff_P_df = Pdiff_P_df.interactive()

# -----------------------------------
# Widget
# -----------------------------------

end = len(file_area_Pdiff_list)

subband_slider = pn.widgets.IntInput(
    name='Subband',
    value=5,
    step=1,
    start=0,
    end=end
)

# -----------------------------------
# Profile Plots
# -----------------------------------

area_inp = iNP_A_df.iloc[:,subband_slider].hvplot(color="steelblue")
profile_inp = iNP_P_df.iloc[:,subband_slider].hvplot(color="teal",yaxis="left")

area_diff = ipdiff_A_df.iloc[:,subband_slider].hvplot(color="#fc4f30")
profile_diff = ipdiff_P_df.iloc[:,subband_slider].hvplot(color="#e5ae38",yaxis="left")

# -----------------------------------
# Gaussianity Tests
# -----------------------------------

def gaussian_tests(idx):

    datasets = {
        "Norm Area": normProf_A_df.iloc[:,idx],
        "Norm Peak": normProf_P_df.iloc[:,idx],
        "Area Difference": Pdiff_A_df.iloc[:,idx],
        "Peak Difference": Pdiff_P_df.iloc[:,idx]
    }

    rows = []

    for name,data in datasets.items():

        ad_stat, ad_p = normal_ad(data)
        sh_stat, sh_p = shapiro(data)
        dag_stat, dag_p = normaltest(data)

        rows.append({
            "Dataset": name,
            "AD Statistic": ad_stat,
            "AD p-value": ad_p,
            "Shapiro p-value": sh_p,
            "DAgostino p-value": dag_p
        })

    return pd.DataFrame(rows)


def styled_stats(idx):

    df = gaussian_tests(idx)

    pcols = ["AD p-value", "Shapiro p-value", "DAgostino p-value"]

    def highlight(val):
        if val < 0.05:
            return "background-color:#ffcccc"
        return ""

    return df.style.applymap(highlight, subset=pcols)

styled_stats_table = pn.bind(styled_stats, subband_slider)

# -----------------------------------
# Q-Q Plot
# -----------------------------------

def qq_plot(idx):

    data = normProf_A_df.iloc[:,idx]

    fig = plt.figure()

    probplot(data, dist="norm", plot=plt)

    plt.title("Q-Q Plot")

    return fig

qq_panel = pn.bind(qq_plot, subband_slider)

# -----------------------------------
# Heatmaps (Binary Gaussian Test)
# -----------------------------------

def ad_heatmap_area():

    subbands = []
    binary_vals = []

    for i, col in enumerate(Pdiff_A_df.columns):

        _, p = normal_ad(Pdiff_A_df.iloc[:, i])

        subbands.append(col)

        if p < 0.05:
            binary_vals.append(0)   # non-Gaussian
        else:
            binary_vals.append(1)   # Gaussian

    df = pd.DataFrame({
        "Subband": subbands,
        "Metric": ["Area Difference"] * len(subbands),
        "Gaussian": binary_vals
    })

    return df.hvplot.heatmap(
        x="Subband",
        y="Metric",
        C="Gaussian",
        cmap=["#ff4d4d", "#2ecc71"],   # red / green
        clim=(0,1),
        colorbar=False,
        xrotation=90,
        height=200,
        title="Area Difference Gaussianity (AD test)"
    ).opts(width=900,
    xrotation=90,
    fontsize={'xticks':8}
)


def ad_heatmap_peak():

    subbands = []
    binary_vals = []

    for i, col in enumerate(Pdiff_P_df.columns):

        _, p = normal_ad(Pdiff_P_df.iloc[:, i])

        subbands.append(col)

        if p < 0.05:
            binary_vals.append(0)
        else:
            binary_vals.append(1)

    df = pd.DataFrame({
        "Subband": subbands,
        "Metric": ["Peak Difference"] * len(subbands),
        "Gaussian": binary_vals
    })

    return df.hvplot.heatmap(
        x="Subband",
        y="Metric",
        C="Gaussian",
        cmap=["#ff4d4d", "#2ecc71"],
        clim=(0,1),
        colorbar=False,
        xrotation=90,
        height=200,
        title="Peak Difference Gaussianity (AD test)"
    ).opts(width=900,
    xrotation=90,
    fontsize={'xticks':8}
)


heatmap_area = ad_heatmap_area()
heatmap_peak = ad_heatmap_peak()



# -----------------------------------
# Exit buttons
# -----------------------------------

def exit_dashboard(event=None):
    sys.exit()

exit_button = pn.widgets.Button(name='Exit', button_type='danger')
exit_button.on_click(exit_dashboard)

close_tab_js = "window.close();"

close_button = pn.widgets.Button(name='Close Tab', button_type='primary')
close_button.js_on_click(args={}, code=close_tab_js)

# -----------------------------------
# Dashboard Layout
# -----------------------------------

template = pn.template.FastListTemplate(

title='NB Timing Tests',

sidebar=[

pn.pane.Markdown("# Tests to determine the number of subbands"),

subband_slider,

pn.pane.Markdown(
"Move the selector to browse subbands and evaluate Gaussianity."
)

],

main=[

# -------------------------------
# Top row: profile comparisons
# -------------------------------

pn.Row(

pn.Column(
'## Normalization by Area / Peak',
pn.Swipe(area_inp, profile_inp),
sizing_mode='scale_both'
),

pn.Column(
'## Normalization Difference',
pn.Swipe(area_diff, profile_diff),
sizing_mode='scale_both'
)

),

# -------------------------------
# Bottom row: statistics
# -------------------------------

pn.Row(

pn.Column(
"### Gaussianity Tests",
styled_stats_table
),

pn.Column(
"### AD p-value Heatmaps",
heatmap_area,
heatmap_peak
)

),

pn.Row(

pn.pane.Markdown("### Click 'Exit' then 'Close Tab'"),

exit_button,
close_button

)

],

accent_base_color="#88d8b0",
header_background="#88d8b0"

)

template.show()
template.servable()
