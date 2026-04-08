import traceback
try:
    from backend.data_manager import dataset_profile, schema_context
    from backend.insights import generate_chat_suggestions, generate_upload_insights
    from execution.sandbox import SecurePythonExecutor, UnsafeCodeError
    import pandas as pd
    print("IMPORTS SUCCESSFUL")
    
    frame = pd.DataFrame({"region": ["East", "West"], "sales": [10, 20]})
    schema = schema_context(frame)
    print("SCHEMA SUCCESSFUL")
    print("ALL OK")
except Exception as e:
    traceback.print_exc()
