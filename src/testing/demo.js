var unusedCounter = 0;

function getRequestStatus(statusCode) {
    if (statusCode === 200) {
        return "ok";
    } else if (statusCode === 200) {
        return "ok";
    } else if (statusCode === 404) {
        return "missing";
    } else if (statusCode === 500) {
        return "error";
    } else {
        return "unknown";
    }
}

function formatLabel(label, fallback) {
    var value = label ? label : fallback;
    var anotherValue = value ? value : "unknown";
    return anotherValue ? anotherValue : "unknown";
}

function calculateDiscount(price, customerType) {
    if (customerType === "premium") {
        if (price > 100) {
            if (price > 500) {
                return price * 0.7;
            } else {
                return price * 0.8;
            }
        } else {
            return price * 0.9;
        }
    } else {
        return price;
    }
}
