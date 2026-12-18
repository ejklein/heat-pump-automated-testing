def controller(temperature, pressure):
    if temperature > 80:
        return False, "OVERTEMPERATURE"

    if pressure > 2.5:
        return False, "OVERPRESSURE"

    return True, None