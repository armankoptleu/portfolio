from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
base = Path(__file__).resolve().parent
df = pd.read_csv(base / 'cleaned_data.csv').drop_duplicates()
features = ['rooms','area_m2','floor','total_floors','year','apartment_age','district']
data = df[features + ['price']].dropna()
X = pd.get_dummies(data[features], columns=['district'], drop_first=True)
y = data['price']
X_train, X_test, y_train, y_test = train_test_split(X,y,test_size=.2,random_state=42)
for name, model in [('Linear regression', LinearRegression()), ('Random forest', RandomForestRegressor(n_estimators=100,max_depth=12,random_state=42,n_jobs=-1))]:
    model.fit(X_train,y_train)
    pred=model.predict(X_test)
    print(name, 'RMSE:', mean_squared_error(y_test,pred)**.5, 'R2:',r2_score(y_test,pred))
print('Rows:',len(data),'Test rows:',len(y_test))
