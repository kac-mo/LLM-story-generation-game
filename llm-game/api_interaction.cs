using Godot;
using System;
using System.Text;
using System.Text.Json;

public partial class api_interaction : Control
{
	private HttpRequest _httpRequest;
	private Button _generateButton;
	private HSlider _characterSlider;
	private Label _sliderLabel;
	private bool _isRequestInProgress = false;

	
	private int _numCharactersToGenerate = 5; // Example: generate 5 characters
	private int _currentRequestIndex = 0;


	public override void _Ready()
	{
		_httpRequest = GetNode<HttpRequest>("HTTPRequest");
		_generateButton = GetNode<Button>("GenerateButton");
		_characterSlider = GetNode<HSlider>("CharacterSliderContainer/CharacterSlider");
		_sliderLabel = GetNode<Label>("CharacterSliderContainer/SliderLabel");

		_characterSlider.ValueChanged += OnSliderValueChanged;
		_numCharactersToGenerate = (int)_characterSlider.Value;
		_sliderLabel.Text = $"Amount of characters to generate: {_numCharactersToGenerate}";


		_generateButton.Pressed += OnGeneratePressed;
		_httpRequest.RequestCompleted += OnRequestCompleted;
	}
	
	private void OnSliderValueChanged(double value)
	{
		_numCharactersToGenerate = (int)value;
		_sliderLabel.Text = $"Amount of characters to generate: {_numCharactersToGenerate}";
	}


	private void OnGeneratePressed()
	{
		GD.Print("Button pressed");
		CleanOldCharacterFiles();
		_currentRequestIndex = 0;
		SendCharacterRequest(_currentRequestIndex);
	}
	
	private void SendCharacterRequest(int index)
	{
		if (_isRequestInProgress)
		{
			GD.PrintErr("Request already in progress. Skipping request ", index);
			return;
		}

		_isRequestInProgress = true;
		
		string url = "http://localhost:8080/generate";
		string prompt = "Generate a suspicious character with a fake passport";
		var jsonData = JsonSerializer.Serialize(new { prompt = prompt });
		string[] headers = { "Content-Type: application/json" };

		var error = _httpRequest.Request(
			url,
			headers,
			HttpClient.Method.Post,
			jsonData
		);

		if (error == Error.Ok)
		{
			_isRequestInProgress = true;  // Only set to true if request was successfully started
			GD.Print($"Request {index + 1} started.");
		}
		else
		{
			GD.PrintErr($"Request {index + 1} failed to start: {error}");
		}
	}
	
	private void OnRequestCompleted(long result, long responseCode, string[] headers, byte[] body)
	{
		_isRequestInProgress = false;
		
		if (responseCode == 200)
		{
			try
			{
				string jsonResponse = Encoding.UTF8.GetString(body);
				GD.Print("Full JSON response: ", jsonResponse);
				var response = JsonSerializer.Deserialize<JsonElement>(jsonResponse);

				if (response.TryGetProperty("response", out JsonElement generated))
				{
					string output = generated.ToString();
					GD.Print($"Model response for character {_currentRequestIndex + 1}");

					// Save to file
					SaveCharacterToFile(_currentRequestIndex, output);

					_currentRequestIndex++;
					
					if (_currentRequestIndex < _numCharactersToGenerate)
					{
						// Queue next request using CallDeferred (avoids re-entry issues)
						CallDeferred(nameof(SendCharacterRequest), _currentRequestIndex);
					}
					else
					{
						GD.Print("All characters generated.");
						
						GetTree().ChangeSceneToFile("res://character_screen.tscn");
					}
				}
				else
				{
					GD.Print("Unexpected response format.");
				}
			}
			catch (Exception ex)
			{
				GD.PrintErr("JSON parse error: ", ex.Message);
			}
		}
		else
		{
			GD.PrintErr("Request failed. Code: ", responseCode);
		}
	}
	
	private void SaveCharacterToFile(int index, string content)
	{
		string filename = $"user://character_{index + 1}.json";
		try
		{
			using var file = FileAccess.Open(filename, FileAccess.ModeFlags.Write);
			file.StoreString(content);
			GD.Print($"Saved character to {filename}");
		}
		catch (Exception ex)
		{
			GD.PrintErr("Failed to save file: ", ex.Message);
		}
	}
	
	private void CleanOldCharacterFiles()
	{
		// Open the user:// directory
		var dir = DirAccess.Open("user://");
		if (dir == null)
		{
			GD.PrintErr("Could not open user:// directory for cleanup.");
			return;
		}

		dir.ListDirBegin();
		string fileName;
		while ((fileName = dir.GetNext()) != "")
		{
			// skip “.” and “..”
			if (dir.CurrentIsDir())
				continue;

			if (fileName.StartsWith("character_") && fileName.EndsWith(".json"))
			{
				var filePath = $"user://{fileName}";
				var err = dir.Remove(filePath);
				if (err == Error.Ok)
					GD.Print($"Deleted old file {filePath}");
				else
					GD.PrintErr($"Failed to delete {filePath}: {err}");
			}
		}
		dir.ListDirEnd();
	}
}
