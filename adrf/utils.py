import inspect


# NOTE This function was taken from the python library and modified
# to allow an exclusion list and avoid recursion errors.
import inspect


# NOTE This function was taken from the python library and modified
# to allow an exclusion list and avoid recursion errors.
def getmembers(object, predicate, exclude_names=[]):
    """Get members of an object, filtered by predicate and excluding specified names."""
    results = []
    exclude_set = set(exclude_names)
    seen = set()
    
    # Get the class hierarchy to traverse
    try:
        if hasattr(object, '__class__'):
            classes = [object.__class__]
        else:
            classes = [type(object)]
    except Exception:
        return results
    
    # Traverse the class hierarchy without recursion to avoid recursion errors
    for cls in classes:
        # Use MRO to get the full inheritance chain
        try:
            mro = cls.__mro__
        except Exception:
            mro = [cls]
        
        for base in mro:
            if base in seen:
                continue
            seen.add(base)
            
            # Get members from the class __dict__
            try:
                for name, value in base.__dict__.items():
                    if name in exclude_set:
                        continue
                    
                    try:
                        member = getattr(object, name)
                    except Exception:
                        continue
                    
                    if predicate is None or predicate(member):
                        results.append((name, member))
            except Exception:
                continue
    
    return results
