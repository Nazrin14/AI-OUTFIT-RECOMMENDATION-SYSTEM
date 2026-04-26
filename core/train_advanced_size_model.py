import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib

data = pd.read_csv("core/advanced_size_dataset.csv")

X = data[["shoulder","torso","hip","ratio","height"]]
y = data["size"]

model = RandomForestClassifier(n_estimators=200)

model.fit(X,y)

joblib.dump(model,"core/advanced_size_model.pkl")

print("Advanced size model trained")