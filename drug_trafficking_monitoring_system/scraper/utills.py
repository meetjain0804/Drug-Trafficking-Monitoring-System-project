def calculate_severity(message):
    message = message.lower()
    severity = 1

    if any(word in message for word in ['lsd', 'heroin', 'cocaine', 'mdma']):
        severity = 4
    if any(word in message for word in ['buy now', 'contact me', 'delivery', 'order', 'deal']):
        severity = max(severity, 3)
    if any(word in message for word in ['weed', 'ganja', 'marijuana']):
        severity = max(severity, 2)
    if any(symbol in message for symbol in ['@', '+91', 'http', 't.me']):
        severity = max(severity, 5)  # Contact info is dangerous

    return severity
