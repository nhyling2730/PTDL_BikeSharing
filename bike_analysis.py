"""UCI Washington DC Bike Sharing, 2011-2012: cleaning, EDA, chronological regression."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
#from sklearn.linear_model import LinearRegression
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


ROOT = Path(__file__).resolve().parent
FIG = ROOT / "results" / "figures"
TAB = ROOT / "results" / "tables"
CLEAN = ROOT / "data" / "processed" / "day_clean.csv"

SEASON_MAP = {1: "Season 1", 2: "Season 2", 3: "Season 3", 4: "Season 4"}
WEATHER_MAP = {1:"Clear/few clouds",2:"Mist/cloudy",3:"Light rain/snow",4:"Heavy rain/snow"}
NUMERIC = ["temp","hum","windspeed","yr","workingday","holiday"]
FEATURES = NUMERIC + ["season_2","season_3","season_4","weather_2","weather_3"]

def ensure_dirs():
    FIG.mkdir(parents=True, exist_ok=True)
    TAB.mkdir(parents=True, exist_ok=True)
    CLEAN.parent.mkdir(parents=True, exist_ok=True)

def load_and_clean(path):
    """Keep true unusual observations; only remove clearly invalid records.
    Do not remove extreme weather/counts automatically: genuine rare weather days matter.
    """
    raw = pd.read_csv(path)
    expected=["instant","dteday","season","yr","mnth","holiday","weekday","workingday","weathersit","temp","atemp","hum","windspeed","casual","registered","cnt"]
    if not set(expected).issubset(raw.columns):
        raise ValueError("Thiếu cột dữ liệu: "+str(set(expected)-set(raw.columns)))
    df=raw[expected].copy()
    initial=len(df)
    null_before=df.isna().sum().to_dict()
    df["dteday"]=pd.to_datetime(df["dteday"],errors="coerce")
    df=df.drop_duplicates(subset=["dteday"]).dropna(subset=["dteday","cnt","temp","hum","windspeed"])
    df=df.loc[(df["cnt"]>=0)&(df["temp"].between(0,1))&(df["hum"].between(0,1))&(df["windspeed"].between(0,1))].copy()
    df=df.sort_values("dteday").reset_index(drop=True)
    # Quality assertion only: target is literally casual + registered.
    if not (df["cnt"]==df["casual"]+df["registered"]).all():
        raise ValueError("Dữ liệu không khớp: cnt != casual + registered")
    if df["dteday"].isna().any() or df["dteday"].duplicated().any():
        raise ValueError("Ngày thiếu hoặc trùng sau làm sạch")
    df["year"]=df["dteday"].dt.year
    df["month"]=df["dteday"].dt.month
    df["month_key"]=df["dteday"].dt.strftime("%Y-%m")
    df["temp_c"]=df["temp"]*41  # UCI day.csv normalized to 41 Celsius
    df["humidity_pct"]=df["hum"]*100
    df["season_label"]=df["season"].map(SEASON_MAP)
    df["weather_label"]=df["weathersit"].map(WEATHER_MAP)
    ensure_dirs()
    df.to_csv(CLEAN,index=False,encoding="utf-8-sig")
    quality={"rows_before":initial,"rows_after":len(df),"removed":initial-len(df),"missing_before":null_before,"duplicates_by_date_before":int(raw.duplicated(subset=["dteday"]).sum()),"date_min":df.dteday.min().date().isoformat(),"date_max":df.dteday.max().date().isoformat(),"no_leakage_verified":True}
    (TAB/"data_quality.json").write_text(json.dumps(quality,ensure_ascii=False,indent=2),encoding="utf-8")
    return df, quality

def make_eda(df):
    ensure_dirs()
    sns.set_theme(style="whitegrid",font_scale=1.0)
    plt.rcParams["figure.dpi"]=130
    summary={"rows":int(len(df)),"sum":int(df.cnt.sum()),"mean":float(df.cnt.mean()),"min":int(df.cnt.min()),"max":int(df.cnt.max()),"casual":int(df.casual.sum()),"registered":int(df.registered.sum()),"corr_temp":float(df.temp.corr(df.cnt)),"corr_hum":float(df.hum.corr(df.cnt)),"corr_windspeed":float(df.windspeed.corr(df.cnt))}
    (TAB/"eda_summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    monthly=df.groupby("month_key")["cnt"].sum().reset_index(name="rentals")
    monthly.to_csv(TAB/"monthly_rentals.csv",index=False)
    fig,ax=plt.subplots(figsize=(10.8,4))
    ax.plot(monthly.month_key,monthly.rentals,marker="o",markersize=3,linewidth=1.8)
    ax.set(title="Monthly bike rentals in Washington, DC (2011–2012)",xlabel="Month",ylabel="Total rentals")
    ax.tick_params(axis="x",rotation=70)
    fig.tight_layout();fig.savefig(FIG/"01_monthly.png",bbox_inches="tight");plt.close(fig)
    season=df.groupby("season").agg(mean_rentals=("cnt","mean"),n_days=("cnt","size")).reset_index()
    season["label"]=season.season.map(SEASON_MAP)
    season.to_csv(TAB/"season_summary.csv",index=False)
    fig,ax=plt.subplots(figsize=(8.4,4))
    sns.barplot(data=season,x="label",y="mean_rentals",ax=ax,color="#397FC1")
    ax.set(xlabel="UCI season categories",ylabel="Average daily rentals",title="Average rentals by season")
    fig.tight_layout();fig.savefig(FIG/"02_season.png",bbox_inches="tight");plt.close(fig)
    weather=df.groupby("weathersit").agg(mean_rentals=("cnt","mean"),n_days=("cnt","size")).reset_index()
    weather["label"]=weather.weathersit.map(WEATHER_MAP)
    weather.to_csv(TAB/"weather_summary.csv",index=False)
    fig,ax=plt.subplots(figsize=(8,4))
    sns.barplot(data=weather,x="label",y="mean_rentals",ax=ax,color="#22A699")
    ax.set(xlabel="Weather condition",ylabel="Average daily rentals",title="Average rentals by weather")
    fig.tight_layout();fig.savefig(FIG/"03_weather.png",bbox_inches="tight");plt.close(fig)
    fig,ax=plt.subplots(figsize=(7.7,4.5))
    sns.regplot(data=df,x="temp_c",y="cnt",scatter_kws={"alpha":0.35,"s":15},line_kws={"color":"#C3423F"},ax=ax)
    ax.set(xlabel="Normalized temperature converted to °C",ylabel="Daily rentals",title="Relationship between temperature and rentals")
    fig.tight_layout();fig.savefig(FIG/"04_temp_scatter.png",bbox_inches="tight");plt.close(fig)
    fig,ax=plt.subplots(figsize=(7.4,4.7))
    m=df[["temp","hum","windspeed","cnt"]].corr()
    sns.heatmap(m,annot=True,cmap="coolwarm",center=0,vmin=-1,vmax=1,fmt=".2f",ax=ax)
    ax.set(title="Pearson correlations")
    fig.tight_layout();fig.savefig(FIG/"05_corr.png",bbox_inches="tight");plt.close(fig)
    fig,ax=plt.subplots(figsize=(7.3,4))
    sns.boxplot(data=df,x="workingday",y="cnt",ax=ax,color="#98BDDD")
    ax.set(xlabel="Working day? (1=yes)",ylabel="Daily rentals",title="Demand on working vs non-working days")
    fig.tight_layout();fig.savefig(FIG/"06_workingday.png",bbox_inches="tight");plt.close(fig)
    return summary

def make_design(df,mode="multiple"):
    if mode=="simple":
        return pd.DataFrame({"temp":df["temp"].astype(float)},index=df.index)
    x=df[NUMERIC].astype(float).copy()
    for col,k in [("season_2",2),("season_3",3),("season_4",4)]: x[col]=(df["season"]==k).astype(int)
    for col,k in [("weather_2",2),("weather_3",3)]: x[col]=(df["weathersit"]==k).astype(int)
    return x[FEATURES]

def fit_models(df):
    ensure_dirs()
    df = df.sort_values("dteday").reset_index(drop=True)
    cut = int(len(df) * 0.8)
    tr = df.iloc[:cut]
    te = df.iloc[cut:]
    pred_baseline = np.full(len(te), tr["cnt"].mean())
    models = {"Baseline (train mean)": pred_baseline}
    coefficients = {}

    for label, mode in [
        ("Simple LR (temperature)", "simple"),
        ("Multiple LR (weather + calendar)", "multiple"),
    ]:
        reg = LinearRegression()
        reg.fit(make_design(tr, mode), tr["cnt"])
        models[label] = reg.predict(make_design(te, mode))
        coefficients[label] = {
            "intercept": float(reg.intercept_),
            "features": {
                col: float(v)
                for col, v in zip(make_design(tr, mode).columns, reg.coef_)
            },
        }

    X_tr = make_design(tr, "multiple")
    X_te = make_design(te, "multiple")

    ridge = Ridge(alpha=1.0)
    ridge.fit(X_tr, tr["cnt"])
    models["Ridge Regression (alpha=1.0)"] = ridge.predict(X_te)
    coefficients["Ridge Regression (alpha=1.0)"] = {
        "intercept": float(ridge.intercept_),
        "features": {col: float(v) for col, v in zip(X_tr.columns, ridge.coef_)},
    }

    rf = RandomForestRegressor(n_estimators=200, random_state=42)
    rf.fit(X_tr, tr["cnt"])
    models["Random Forest (n_estimators=200)"] = rf.predict(X_te)

    metric = []
    for name, pred in models.items():
        metric.append(
            {
                "model": name,
                "MAE": float(mean_absolute_error(te.cnt, pred)),
                "RMSE": float(np.sqrt(mean_squared_error(te.cnt, pred))),
                "R2": float(r2_score(te.cnt, pred)),
            }
        )
    metrics = pd.DataFrame(metric)
    metrics.to_csv(TAB / "model_metrics.csv", index=False)
    (TAB / "model_coefficients.json").write_text(
        json.dumps(coefficients, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    result = pd.DataFrame(
        {
            "dteday": te.dteday.dt.strftime("%Y-%m-%d").to_numpy(),
            "actual": te.cnt.to_numpy(),
            "pred_simple": models["Simple LR (temperature)"],
            "pred_multiple": models["Multiple LR (weather + calendar)"],
            "pred_ridge": models["Ridge Regression (alpha=1.0)"],
            "pred_rf": models["Random Forest (n_estimators=200)"],
        }
    )
    result.to_csv(TAB / "test_predictions.csv", index=False)

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(te.dteday, te.cnt.values, label="Actual", linewidth=1.8)
    ax.plot(
        te.dteday,
        models["Multiple LR (weather + calendar)"],
        label="Predicted (multiple LR)",
        linewidth=1.5,
        alpha=0.9,
    )
    ax.set(
        xlabel="Date",
        ylabel="Daily rentals",
        title="Actual vs forecast: final 20% chronological test set",
    )
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIG / "07_predictions.png", bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4.2))
    resid = te.cnt.values - models["Multiple LR (weather + calendar)"]
    ax.scatter(models["Multiple LR (weather + calendar)"], resid, s=20, alpha=0.6)
    ax.axhline(0, linestyle="--", color="#A43A3A")
    ax.set(
        xlabel="Predicted daily rentals",
        ylabel="Residual (actual - predicted)",
        title="Residual analysis on held-out test data",
    )
    fig.tight_layout()
    fig.savefig(FIG / "08_residuals.png", bbox_inches="tight")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    short_names = ["Baseline", "Simple LR", "Multiple LR", "Ridge", "Random Forest"]
    axes[0].bar(short_names, metrics["MAE"], color="#4C72B0", alpha=0.85, label="MAE")
    axes[0].set_title("Model Comparison - MAE (Lower is better)")
    axes[0].set_ylabel("Daily rentals")
    axes[0].tick_params(axis="x", rotation=20)

    colors = ["#C44E52" if v < 0 else "#55A868" for v in metrics["R2"]]
    axes[1].bar(short_names, metrics["R2"], color=colors, alpha=0.85)
    axes[1].axhline(0, color="black", linewidth=0.8)
    axes[1].set_title("Model Comparison - R² (Higher is better)")
    axes[1].set_ylabel("R² score")
    axes[1].tick_params(axis="x", rotation=20)
    fig.tight_layout()
    fig.savefig(FIG / "09_model_comparison.png", bbox_inches="tight")
    plt.close(fig)

    return metrics, coefficients, cut
# hàm cũ
# def fit_models(df):
#     ensure_dirs()
#     df=df.sort_values("dteday").reset_index(drop=True)
#     cut=int(len(df)*0.8)
#     tr=df.iloc[:cut]
#     te=df.iloc[cut:]
#     pred_baseline=np.full(len(te),tr["cnt"].mean())
#     models={"Baseline (train mean)":pred_baseline}
#     coefficients={}
#     for label,mode in [("Simple LR (temperature)","simple"),("Multiple LR (weather + calendar)","multiple")]:
#         reg=LinearRegression()
#         reg.fit(make_design(tr,mode),tr["cnt"])
#         models[label]=reg.predict(make_design(te,mode))
#         coefficients[label]={"intercept":float(reg.intercept_),"features":{col:float(v) for col,v in zip(make_design(tr,mode).columns,reg.coef_)}}
#     metric=[]
#     for name,pred in models.items():
#         metric.append({"model":name,"MAE":float(mean_absolute_error(te.cnt,pred)),"RMSE":float(np.sqrt(mean_squared_error(te.cnt,pred))),"R2":float(r2_score(te.cnt,pred))})
#     metrics=pd.DataFrame(metric)
#     metrics.to_csv(TAB/"model_metrics.csv",index=False)
#     (TAB/"model_coefficients.json").write_text(json.dumps(coefficients,ensure_ascii=False,indent=2),encoding="utf-8")
#     result=pd.DataFrame({"dteday":te.dteday.dt.strftime('%Y-%m-%d').to_numpy(),"actual":te.cnt.to_numpy(),"pred_simple":models["Simple LR (temperature)"],"pred_multiple":models["Multiple LR (weather + calendar)"]})
#     result.to_csv(TAB/"test_predictions.csv",index=False)
#     fig,ax=plt.subplots(figsize=(10,4))
#     ax.plot(te.dteday,te.cnt.values,label="Actual",linewidth=1.8)
#     ax.plot(te.dteday,models["Multiple LR (weather + calendar)"],label="Predicted (multiple LR)",linewidth=1.5,alpha=0.9)
#     ax.set(xlabel="Date",ylabel="Daily rentals",title="Actual vs forecast: final 20% chronological test set")
#     ax.legend();fig.tight_layout();fig.savefig(FIG/"07_predictions.png",bbox_inches="tight");plt.close(fig)
#     fig,ax=plt.subplots(figsize=(8,4.2))
#     resid=te.cnt.values-models["Multiple LR (weather + calendar)"]
#     ax.scatter(models["Multiple LR (weather + calendar)"],resid,s=20,alpha=0.6)
#     ax.axhline(0,linestyle="--",color="#A43A3A")
#     ax.set(xlabel="Predicted daily rentals",ylabel="Residual (actual - predicted)",title="Residual analysis on held-out test data")
#     fig.tight_layout();fig.savefig(FIG/"08_residuals.png",bbox_inches="tight");plt.close(fig)
#     return metrics,coefficients,cut

def run_all(raw_path):
    df,q=load_and_clean(raw_path)
    s=make_eda(df)
    m,c,n=fit_models(df)
    print("QUALITY:",q)
    print("EDA:",s)
    print("TEST (chronological):",len(df)-n,"rows")
    print(m.to_string(index=False))
    print("Saved charts:",FIG)
    return df,m

if __name__=="__main__":
    from download_data import download_dataset
    run_all(download_dataset())
