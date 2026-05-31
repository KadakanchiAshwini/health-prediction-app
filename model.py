def predict_health(glucose, haemoglobin, cholesterol):

    if glucose > 140 and cholesterol > 240:
        return "High Risk of Diabetes and Heart Disease"

    elif glucose > 125:
        return "Possible Diabetes Risk"

    elif cholesterol > 200:
        return "Possible Cardiovascular Risk"

    elif haemoglobin < 12:
        return "Possible Anaemia Risk"

    else:
        return "Health values appear normal"