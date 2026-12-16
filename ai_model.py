
from sklearn.ensemble import RandomForestRegressor

# Demo training data
# Features: number of requests, average quantity per request
# Target: total water demand in litres

X = [
    [2, 500],
    [3, 500],
    [4, 750],
    [5, 500],
    [6, 1000],
    [7, 750],
    [8, 1000],
    [10, 1000],
    [12, 1500],
    [15, 1000],
    [18, 1500],
    [20, 2000]
]

y = [
    1000, 1500, 3000, 2500,
    6000, 5250, 8000, 10000,
    18000, 15000, 27000, 40000
]

# Train Machine Learning model
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

model.fit(X, y)


def predict_water_demand(request_count, average_quantity):
    prediction = model.predict([
        [request_count, average_quantity]
    ])

    return round(prediction[0])


if __name__ == "__main__":
    result = predict_water_demand(5, 1000)

    print("AI MODEL TRAINED SUCCESSFULLY!")
    print("Predicted Water Demand:", result, "Litres")
