import numpy as np
import pandas as pd
from xgboost import XGBClassifier
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score

FEATURES = ["return_1d","return_5d","return_10d","ema_gap","rsi","macd_gap","volatility_20d","volume_change","range_pct"]

def make_features(prices):
    df = prices.copy()
    close = df["Close"].astype(float)
    volume = df["Volume"].astype(float) if "Volume" in df else pd.Series(index=df.index,dtype=float)
    df["return_1d"] = close.pct_change()
    df["return_5d"] = close.pct_change(5)
    df["return_10d"] = close.pct_change(10)
    ema20 = close.ewm(span=20,adjust=False).mean()
    ema50 = close.ewm(span=50,adjust=False).mean()
    df["ema_gap"] = ema20/ema50 - 1
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain/loss.replace(0,np.nan)
    df["rsi"] = (100-100/(1+rs))/100
    macd = close.ewm(span=12,adjust=False).mean()-close.ewm(span=26,adjust=False).mean()
    df["macd_gap"] = (macd-macd.ewm(span=9,adjust=False).mean())/close
    df["volatility_20d"] = df["return_1d"].rolling(20).std()
    df["volume_change"] = volume.pct_change().replace([np.inf,-np.inf],np.nan)
    df["range_pct"] = (df["High"]-df["Low"])/close
    return df.replace([np.inf,-np.inf],np.nan)

def train_and_predict(prices,horizon):
    df = make_features(prices)
    future_return = df["Close"].shift(-horizon)/df["Close"]-1
    df["target"] = np.where(future_return.notna(),(future_return>0).astype(int),np.nan)
    labelled = df.dropna(subset=FEATURES+["target"])
    latest = df.dropna(subset=FEATURES).iloc[[-1]]
    if len(labelled)<250 or latest.empty:
        raise ValueError("Not enough usable history for this model.")
    split = int(len(labelled)*.8)
    train_end = split-horizon
    if train_end<100 or len(labelled)-split<30:
        raise ValueError("Not enough observations for a separated train/test split.")
    X,y = labelled[FEATURES],labelled["target"].astype(int)
    X_train,y_train = X.iloc[:train_end],y.iloc[:train_end]
    X_test,y_test = X.iloc[split:],y.iloc[split:]
    if y_train.nunique()<2:
        raise ValueError("Training history contains only one class.")
    model = XGBClassifier(n_estimators=250,max_depth=3,learning_rate=.03,subsample=.85,colsample_bytree=.85,reg_lambda=2,eval_metric="logloss",random_state=42,n_jobs=2)
    model.fit(X_train,y_train)
    pred = model.predict(X_test)
    accuracy = accuracy_score(y_test,pred)
    baseline = DummyClassifier(strategy="most_frequent").fit(X_train,y_train)
    baseline_accuracy = accuracy_score(y_test,baseline.predict(X_test))
    probability = float(model.predict_proba(latest[FEATURES])[0,1])
    return {"up_probability":probability*100,"prediction":"UP" if probability>=.5 else "DOWN",
      "accuracy":float(accuracy),"baseline_accuracy":float(baseline_accuracy),
      "precision":float(precision_score(y_test,pred,zero_division=0)),
      "recall":float(recall_score(y_test,pred,zero_division=0)),
      "train_rows":len(X_train),"test_rows":len(X_test),
      "summary":f"XGBoost estimates a {probability*100:.1f}% probability of an upward move over {horizon} trading days. Historical holdout accuracy: {accuracy*100:.1f}%."}
