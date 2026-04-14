import pandas as pd
from sklearn.linear_model import LinearRegression
import pickle

def train_model():
    data = pd.read_csv('dataset/crop_data.csv')

    # Convert categorical to numeric
    data['Crop'] = data['Crop'].astype('category').cat.codes
    data['Soil'] = data['Soil'].astype('category').cat.codes

    X = data[['Crop', 'Temperature', 'Rainfall', 'Soil', 'Area']]
    y = data['Yield']

    model = LinearRegression()
    model.fit(X, y)

    pickle.dump(model, open('model/model.pkl', 'wb'))

if __name__ == "__main__":
    train_model()