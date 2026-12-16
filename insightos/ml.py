from __future__ import annotations
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error,mean_squared_error,r2_score
def regression_baseline(X_train,y_train,X_test,y_test):
    model=DummyRegressor(strategy='median').fit(X_train,y_train); pred=model.predict(X_test)
    return {'model':'median_baseline','mae':float(mean_absolute_error(y_test,pred)),'rmse':float(mean_squared_error(y_test,pred)**.5),'r2':float(r2_score(y_test,pred))}
def ridge(X_train,y_train,X_test,y_test):
    model=Ridge(alpha=10).fit(X_train,y_train); pred=model.predict(X_test)
    return {'model':'ridge','mae':float(mean_absolute_error(y_test,pred)),'rmse':float(mean_squared_error(y_test,pred)**.5),'r2':float(r2_score(y_test,pred))}
