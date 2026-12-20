from os.path import splitext

def to_escaped_name(s):
    name, ext = splitext(s)

    # TODO Replace all non-alphanumeric characters in `name` with -

    # TODO make all letters in `name` lower case

    # TODO replace duplicate - in `name` with a single -

    # TODO remove any - at the beginning of `name`

    result = result = name + "." + ext if ext else name
    return result
