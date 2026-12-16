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

from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression, Ridge
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC
from sklearn.tree import DecisionTreeClassifier

ALGORITHMS={
    'linear_regression':('regression',LinearRegression),
    'ridge':('regression',Ridge),
    'random_forest_regressor':('regression',lambda:RandomForestRegressor(n_estimators=30,random_state=42,n_jobs=1)),
    'logistic_regression':('classification',lambda:LogisticRegression(max_iter=1000,random_state=42)),
    'decision_tree':('classification',lambda:DecisionTreeClassifier(max_depth=8,random_state=42)),
    'random_forest_classifier':('classification',lambda:RandomForestClassifier(n_estimators=30,random_state=42,n_jobs=1)),
    'knn_classifier':('classification',KNeighborsClassifier),
    'linear_svm':('classification',lambda:LinearSVC(random_state=42)),
    'kmeans':('clustering',lambda:KMeans(n_clusters=3,n_init=10,random_state=42)),
    'pca':('dimensionality_reduction',lambda:PCA(n_components=2,random_state=42)),
}

def fit_algorithm(name, features, target=None):
    if name not in ALGORITHMS:
        raise ValueError('Unknown ML algorithm')
    task, make=ALGORITHMS[name]
    if task in {'regression','classification'} and target is None:
        raise ValueError('Supervised ML requires explicit training labels')
    model = make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),make())
    return model.fit(features,target) if target is not None else model.fit(features)
