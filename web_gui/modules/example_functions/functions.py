__author__ = 'mkv-aql'


# functions.py

def process_input(string, age, subscribe):
    """
    A simple function to process form input.
    You can expand this to include database operations,
    calculations, or other logic.
    """
    # Process checkbox value (it will be 'yes' if checked, None if not)
    newsletter_status = "subscribed" if subscribe == "yes" else "not subscribed"

    result_message = (
        f"Hello, {string}! You are {age} years old, "
        f"and you have {newsletter_status} to the newsletter."
    )
    return result_message


class StringReverser:
    """
    Example class that can manipulate strings.
    """

    def reverse(self, text: str) -> str:
        return text[::-1]
