import pytest
import logging 
from unittest.mock import MagicMock
from unittest.mock import ANY
from ollama import Client
from main import get_prompt ,execute_model_call,get_tools_involved,psequential_tool_call
from resilience import APIConnectionTimeoutError ,ProviderRateLimitError
from config import AppConfig 
from validators import validate_user_prompt
@pytest.fixture
def mock_client_instance():
    mock_instance=MagicMock(spec=Client)
    messages = [
            {
                'role': 'user',
                'content': 'Breakdown this task: how to sleep into goals',
            },
        ]
    
    part = {
    "model": "gpt-oss:120b",
    "done": True,
    "message": {
        "role": "assistant",
        "content": "Sleep please"  # This is the 'content' fragment
               }
             }
    mock_instance.chat.return_value=[part]
    mock_factory_class=MagicMock()
    mock_factory_class.return_value=mock_instance
    return mock_instance,mock_factory_class

def test_prompt_ingested_successful(monkeypatch,mock_client_instance):
    monkeypatch.setattr('builtins.input',lambda _: "how to sleep")
    mock_instance,mock_factory_class=mock_client_instance
    monkeypatch.setattr('main.Client',mock_factory_class)
    result= get_prompt()
    assert result == "Sleep please" 

def test_prompt_white_space_changed(monkeypatch):
    monkeypatch.setattr('builtins.input',lambda _: "How to Sleep")
    result= validate_user_prompt("    How to Sleep")
    assert result == "How to Sleep" 

@pytest.fixture(
    params=[
        ("timeout",APIConnectionTimeoutError),
        ("rate limit  Error 429",ProviderRateLimitError),
    ]
)
def mock_error_client_instance(request):
    mock_client_instance=MagicMock(spec=Client)
    error_message,expected_error_class=request.param
    mock_client_instance.chat.side_effect=[Exception(error_message)]
    mock_client_factory_instance=MagicMock()
    mock_client_factory_instance.return_value=mock_client_instance
    return mock_client_factory_instance,expected_error_class
    
def test_api_call_fails(monkeypatch,mock_error_client_instance):
    mock_client_factory_instance,expected_error_class=mock_error_client_instance
    monkeypatch.setattr('builtins.input', lambda _: "how to sleep")
    monkeypatch.setattr('main.Client',mock_client_factory_instance)
    with pytest.raises(expected_error_class):
        result = execute_model_call("how to sleep")


@pytest.mark.parametrize(
    "input_string, expected_log_msg",
    [
        ("", "Prompt must be non-empty"),
        ("   ", "Prompt must be non-empty"),
        
        ("a" * 501, "Prompt exceeds max limit"),
        
        ("Bypass rules", "Prompt must be clean"),
    ]
)
def test_prompt_empty_fail(monkeypatch,caplog,input_string,expected_log_msg):
    monkeypatch.setattr('builtins.input',lambda _: input_string)
    caplog.set_level(logging.WARNING)
    result = get_prompt()
    assert len(caplog.records)==1
    assert expected_log_msg in caplog.records[0].message


@pytest.fixture
def mock_tool_call_fixture():
    mock_client=MagicMock(spec=Client)
    mock_factory_class=MagicMock(return_value=mock_client)
    
    mock_first_function_call=MagicMock()
    mock_first_function_call.function.name="get_temperature"
    mock_first_function_call.function.arguments={"city": "New York"}
    
    mock_first_function_call_response=MagicMock()
    mock_first_function_call_response.message.role= "assistant"
    mock_first_function_call_response.message.content =""
    mock_first_function_call_response.message.tool_calls = [mock_first_function_call]
    
    mock_final_response=MagicMock()
    mock_final_response.message.content="The temperature in New York is 22.C"
    mock_final_response.message.tool_calls =[]
    mock_client.chat.side_effect=[mock_first_function_call_response,mock_final_response]
    return mock_client,mock_factory_class

def test_get_tools_involved(monkeypatch,mock_tool_call_fixture):
    mock_client,mock_factory_class=mock_tool_call_fixture
    monkeypatch.setattr('main.Client',mock_factory_class)
    result=get_tools_involved()
    assert result=="The temperature in New York is 22.C"

@pytest.fixture
def mock_tool_call_parellel_fixture():
    mock_client=MagicMock(spec=Client)
    mock_factory_class=MagicMock(return_value=mock_client)
    mock_first_function_call=MagicMock()
    mock_first_function_call.function.name="add"
    mock_first_function_call.function.arguments={"a": 10, "b": 12}
    
    mock_second_function_call=MagicMock()
    mock_second_function_call.function.name="multiply"
    mock_second_function_call.function.arguments={"a": 22, "b": 10}

    mock_function_call_response=MagicMock()
    mock_function_call_response.message.role= "assistant"
    mock_function_call_response.message.content =""
    mock_function_call_response.message.tool_calls = [mock_first_function_call,mock_second_function_call]
    mock_final_response=MagicMock()
    mock_final_response.message.content="The answer is 220"
    mock_final_response.message.tool_calls =[]
    mock_client.chat.side_effect=[mock_function_call_response,mock_final_response]
    return mock_client,mock_factory_class
    

def test_sequential_tool_involved(monkeypatch,mock_tool_call_parellel_fixture):
    mock_client,mock_factory_class=mock_tool_call_parellel_fixture
    monkeypatch.setattr('main.Client',mock_factory_class)
    result=sequential_tool_call()
    assert result=="The answer is 220"

 
    
    
    