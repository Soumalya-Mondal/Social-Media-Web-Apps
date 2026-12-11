# Define "home_route" Function
def home_route() -> dict[str, str]:
    # Return Success:S1
    try:
        return {'status' : 'SUCCESS', 'file_name' : 'Home-Route', 'step' : '1', 'message' : 'Home Route Executed Successfully'}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Home-Route', 'step' : '1', 'message' : str(error)}
