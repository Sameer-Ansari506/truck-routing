METERS_PER_MILE = 1609.344
KG_PER_LB = 0.45359237
CM_PER_INCH = 2.54


def meters_to_miles(meters: float) -> float:
    return meters / METERS_PER_MILE


def pounds_to_kilograms(pounds: float) -> float:
    return pounds * KG_PER_LB


def centimeters_to_inches(centimeters: float) -> float:
    return centimeters / CM_PER_INCH
