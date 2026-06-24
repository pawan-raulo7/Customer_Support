from config import LLM_BACKEND
from utils.ollama_client import call_ollama
from utils.gemini_client import call_gemini_api

def get_llm_response(prompt, system_prompt=None, stream=False):
    """
    Unified interface to call the configured LLM backend.
    """
    if LLM_BACKEND == "ollama":
        return call_ollama(prompt, system_prompt=system_prompt, stream=stream)
    elif LLM_BACKEND == "gemini":
        # Gemini client currently doesn't support real streaming in the provided script,
        # so we wrap the response in a generator if streaming is requested.
        if stream:
            return _stream_gemini_wrapper(prompt, system_prompt)
        return call_gemini_api(prompt, system_prompt=system_prompt)
    else:
        error_msg = f"Unsupported LLM_BACKEND: {LLM_BACKEND}"
        if stream:
            # Return a simple generator object instead of using yield here
            return (chunk for chunk in [error_msg])
        return error_msg

def _stream_gemini_wrapper(prompt, system_prompt):
    """
    Simple wrapper to make Gemini response iterable for streaming UI.
    Note: Real streaming could be implemented in gemini_client.py using v1beta/models/{model}:streamGenerateContent
    """
    response = call_gemini_api(prompt, system_prompt=system_prompt)
    
    # If it's an error message from the client
    if response.startswith("[") and "Error" in response:
        yield f"\n{response}\n"
        return

    # Yield the whole response at once to mimic streaming if real streaming is not yet implemented
    yield response
