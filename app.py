import pandas as pd
import streamlit as st
import plotly.express as px
import seaborn as sns
import matplotlib.pyplot as plt
st.set_page_config(page_title="Census 2011",layout="wide")
@st.cache_data
def load_data():
    df = pd.read_csv("india_2011.csv")
    df1 = pd.read_csv("indistrict.csv")
    return df, df1

df, df1 = load_data()



#Map view

state=list(df["State name"].unique())
state.insert(0,"Overall India")
info=list(df.columns[3:-2])
dist=df['District name'].tolist()
st.title("India Census 2011")

df["sex_ratio"]=df["sex_ratio"]*10


tab1,tab2=st.tabs(["Map View","Analysis"])

with tab1:
        left_men,right_men=st.columns([1,3])
        with left_men:
            sel_state = st.selectbox("select state", state)
            primary = st.selectbox("Primary Parameter", info)
            secondary = st.selectbox("Secondary Parameter", info)
            state_df = df[df["State name"] == sel_state]
            st_dist = state_df['District name']
            plot = st.button("Plot Graph")
            zoom_level = 5.5
            center_lat = state_df['Latitude'].mean()
            center_lon = state_df['Longitude'].mean()
        with right_men:

            if plot:
                if sel_state == "Overall India":
                    fig = px.scatter_mapbox(df, lat="Latitude", lon="Longitude", size=primary, color=secondary,
                                            color_continuous_scale="Plasma", hover_name='District name', size_max=30, zoom=3,
                                            mapbox_style="carto-positron", width=1500, height=700)
                    st.plotly_chart(fig, use_container_width=True, theme=None)
                else:
                    fig = px.scatter_mapbox(state_df, lat="Latitude", lon="Longitude", size=primary, color=secondary,
                                            color_continuous_scale="Plasma", hover_name='District name', size_max=30, zoom=3,
                                            mapbox_style="carto-positron", width=1500, height=700 )
                    fig.update_layout(
                        mapbox_style="carto-positron",
                        mapbox_zoom=zoom_level,
                        mapbox_center={"lat": center_lat, "lon": center_lon},
                        margin={"r": 0, "t": 0, "l": 0, "b": 0}
                    )
                    st.plotly_chart(fig, use_container_width=True, theme=None)

# Analysis
with tab2:

        df2 = df1[~df1["State name"].isin(["NCT OF DELHI","PONDICHERRY","CHANDIGARH","DAMAN AND DIU","DADRA AND NAGAR HAVELI"])]

        C1,C2,C3,C4=st.columns(4)
        with C1:
            hig=df2.groupby("State name")["Population"].sum().sort_values(ascending=False).head(1).index
            st.metric("Most Populated State",str(hig[0]))
        with C2:
            sex=df2.groupby("State name")["sex_ratio"].mean().sort_values(ascending=False).head().index
            st.metric("Highest sex ratio",str(sex[0]))
        with C3:
            lit = df2.groupby("State name")["Literacy rate"].mean().sort_values(ascending=False).head().index
            st.metric("Highest Literacy Rate", str(lit[0]))
        with C4:
            rat= df2.groupby("State name")["Dependecy Ratio"].mean().sort_values().head().index.to_list()
            st.metric("Lowest Dependency Burden", str(rat[0]))

        st.divider()
        check=st.checkbox("Click if want the lower value from range")
        A1,A2=st.columns(2)
        with A1:
            min_lit = st.slider(
                "Minimum Literacy Rate (%)",
                min_value=float(df1["Literacy rate"].min()),
                max_value=float(df1["Literacy rate"].max()),
                value=float(df1["Literacy rate"].min())
            )
        with A2:
            min_sex = st.slider(
                "Minimum Sex Ratio",
                min_value=float(df1["sex_ratio"].min()),
                max_value=float(df1["sex_ratio"].max()),
                value=float(df1["sex_ratio"].min())
            )
        if check:
            filtered_districts = df1[(df1["Literacy rate"] <= min_lit) & (df1["sex_ratio"] <= min_sex)]
        else:
            filtered_districts=df1[(df1["Literacy rate"]>=min_lit)&(df1["sex_ratio"]>=min_sex)]
        st.header("Filtered District Results:-")
        st.write(f"found {len(filtered_districts)} districts maching your criteria:")
        st.dataframe(filtered_districts[["District name", "State name", "Population", "Literacy rate", "sex_ratio"]],hide_index=True)

        #top5 State
        st.divider()
        top=st.selectbox("Top-5 State",["Population","sex_ratio","Literacy rate"])
        if top=="Population":
            dat=df2.groupby("State name")[top].sum().sort_values(ascending=False).head().reset_index()
            fig=px.bar(dat,x=dat[top],y=dat["State name"],title=f"Top-5 State Population")
            fig.update_layout(xaxis_title="Population", yaxis_title="State Name")
            st.plotly_chart(fig,use_container_width=True)
        elif top=="sex_ratio":
            dat = df2.groupby("State name")[top].mean().sort_values(ascending=False).head().reset_index()
            fig = px.bar(dat, x=dat["sex_ratio"], y=dat["State name"], title=f"Top-5 State sex_ratio")
            fig.update_layout(xaxis_title="Females per 1000 Males",yaxis_title="State Name")
            st.plotly_chart(fig, use_container_width=True)
        else:
            dat = df2.groupby("State name")[top].mean().sort_values(ascending=False).head().reset_index()
            fig = px.bar(dat, x=dat["Literacy rate"], y=dat["State name"], title=f"Top-5 State Literacy rate")
            fig.update_layout(xaxis_title="Literacy rate", yaxis_title="State Name")
            st.plotly_chart(fig, use_container_width=True)
        c1,c2=st.columns(2)
        with c1:
            rel = df1[["Hindus", "Christians", "Muslims", "Sikhs", "Buddhists", "Jains"]].melt().groupby("variable")[
                "value"].sum()
            st.subheader("Religious Demographics")
            fig=px.pie(rel,values=rel.values,names=rel.index)
            st.plotly_chart(fig)
        with c2:
            st.subheader("Religious percentage by state")
            temp = df1[["Hindus", "Christians", "Muslims", "Sikhs", "Buddhists", "Jains", "State name"]].groupby(
                "State name")[["Hindus", "Christians", "Muslims", "Sikhs", "Buddhists", "Jains"]].sum()
            sta=st.selectbox("state name",temp.index.to_list())
            st_rel=temp[temp.index==sta].melt()
            fig = px.pie(st_rel, values="value", names='variable')
            st.plotly_chart(fig)




        #top5 district:
        district = st.selectbox("Top-5 district", ["Population", "sex_ratio", "Literacy rate"])
        if district=="Population":
            dat=df2.groupby("District name")[district].sum().sort_values(ascending=False).head().reset_index()
            fig=px.bar(dat,x=dat[district],y=dat["District name"],title=f"Top-5 District with Population")
            fig.update_layout(xaxis_title="Population", yaxis_title="District name")
            st.plotly_chart(fig,use_container_width=True)
        elif district=="sex_ratio":
            dat = df2.groupby("District name")[district].mean().sort_values(ascending=False).head().reset_index()
            fig = px.bar(dat, x=dat["sex_ratio"], y=dat["District name"], title=f"Top-5 District with  sex_ratio")
            fig.update_layout(xaxis_title="Females per 1000 Males",yaxis_title="District name")
            st.plotly_chart(fig, use_container_width=True)
        else:
            dat = df2.groupby("District name")[district].mean().sort_values(ascending=False).head().reset_index()
            fig = px.bar(dat, x=dat["Literacy rate"], y=dat["District name"], title=f"Top-5 District with Literacy rate")
            fig.update_layout(xaxis_title="Literacy rate", yaxis_title="District name")
            st.plotly_chart(fig, use_container_width=True)
        st.divider()
        st.markdown(
            "Exploring the mathematical relationship between population size, education, gender ratio, and economic burden.")
        corr = ["Population", "sex_ratio", "Literacy rate", "Dependecy Ratio"]
        co = df1[corr].corr()
        fig,ax=plt.subplots(figsize=(6,3))
        sns.heatmap(co, annot=True, cmap='RdYlGn')
        st.pyplot(fig)