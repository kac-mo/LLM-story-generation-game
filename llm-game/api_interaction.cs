using Godot;
using System;
using System.Text;
using System.Text.Json;
using System.Collections.Generic;

public partial class api_interaction : Control
{
	private HttpRequest _httpRequest;
	private Button _generateButton;
	private HSlider _characterSlider;
	private Label _sliderLabel;
	private bool _isRequestInProgress = false;
	private ProgressBar _progressBar;
	private Label _progressLabel;

	private int _numCharactersToGenerate = 5;
	private int _currentRequestIndex = 0;
	private JsonElement _scenarioJson;
	private List<JsonElement> _generatedCharacters = new();
	private bool _murdererAlreadyGenerated = false;
	private Random _rng = new();

	public override void _Ready()
	{
		_httpRequest = GetNode<HttpRequest>("HTTPRequest");
		_generateButton = GetNode<Button>("GenerateButton");
		_characterSlider = GetNode<HSlider>("CharacterSliderContainer/CharacterSlider");
		_sliderLabel = GetNode<Label>("CharacterSliderContainer/SliderLabel");
		_progressBar = GetNode<ProgressBar>("CharacterProgressBar");
		_progressLabel = GetNode<Label>("ProgressLabel");

		_characterSlider.ValueChanged += OnSliderValueChanged;
		_numCharactersToGenerate = (int)_characterSlider.Value;
		_sliderLabel.Text = $"Amount of characters to generate: {_numCharactersToGenerate}";

		_generateButton.Pressed += OnGeneratePressed;
		_httpRequest.RequestCompleted += OnRequestCompleted;
		
		_progressBar.MaxValue = _numCharactersToGenerate;
		_progressBar.Value = 0;
		_progressLabel.Text = $"0 / {_numCharactersToGenerate} characters generated";
		_progressBar.Visible = false;
		_progressLabel.Visible = false;
		_characterSlider.Visible = true;
	}

	private void OnSliderValueChanged(double value)
	{
		_numCharactersToGenerate = (int)value;
		_sliderLabel.Text = $"Amount of characters to generate: {_numCharactersToGenerate}";
		
		_progressBar.MaxValue = _numCharactersToGenerate;
		_progressBar.Value = 0;
		_progressLabel.Text = $"0 / {_numCharactersToGenerate} characters generated";
	}

	private void OnGeneratePressed()
	{
		_progressBar.Visible = true;
		_progressLabel.Visible = true;
		GD.Print("[Game] Generate button pressed.");
		CleanOldCharacterFiles();
		_currentRequestIndex = 0;
		_generatedCharacters.Clear();
		_murdererAlreadyGenerated = false;
		RequestScenario();
		_characterSlider.Visible = false;
	}

	private void RequestScenario()
	{
		GD.Print("[Scenario] Requesting scenario...");
		string url = "http://localhost:8080/generate_scenario";
		string[] headers = { "Content-Type: application/json" };

		var error = _httpRequest.Request(url, headers, HttpClient.Method.Post);

		if (error != Error.Ok)
		{
			GD.PrintErr("[Scenario] Failed to send scenario request: ", error);
		}
	}

	private void RequestCharacter(int index)
	{
		if (_scenarioJson.ValueKind != JsonValueKind.Object)
		{
			GD.PrintErr("[Character] Scenario not available. Cannot generate character.");
			return;
		}

		if (_isRequestInProgress)
		{
			GD.PrintErr("[Character] Request already in progress. Skipping character index ", index);
			return;
		}

		_isRequestInProgress = true;

		string endpoint;
		double chance = 1.0 / (_numCharactersToGenerate - index);
		bool shouldBeMurderer = !_murdererAlreadyGenerated && _rng.NextDouble() < chance;

		if (shouldBeMurderer || (!_murdererAlreadyGenerated && index == _numCharactersToGenerate - 1))
		{
			endpoint = "generate_murderer";
			_murdererAlreadyGenerated = true;
		}
		else
		{
			endpoint = "generate_innocent";
		}

		string url = $"http://localhost:8080/{endpoint}";
		var otherJsonObjects = new List<Dictionary<string, object>>();
		foreach (var element in _generatedCharacters)
		{
			var dict = JsonSerializer.Deserialize<Dictionary<string, object>>(element.ToString());
			if (dict != null)
				otherJsonObjects.Add(dict);
		}

		var characterPayload = new
		{
			scenario = JsonSerializer.Deserialize<Dictionary<string, object>>(_scenarioJson.ToString()),
			other_characters = otherJsonObjects
		};


		string jsonData = JsonSerializer.Serialize(characterPayload);

		string[] headers = { "Content-Type: application/json" };

		GD.Print($"[Character] Sending request to: {url}");
		GD.Print($"[Character] Payload: {jsonData}");

		var error = _httpRequest.Request(
			url,
			headers,
			HttpClient.Method.Post,
			jsonData
		);

		if (error != Error.Ok)
		{
			GD.PrintErr($"[Character] Failed to start request {index + 1}: {error}");
		}
	}

	private void OnRequestCompleted(long result, long responseCode, string[] headers, byte[] body)
	{
		_isRequestInProgress = false;

		string jsonResponse = Encoding.UTF8.GetString(body);
		GD.Print("[HTTP] Raw response:", jsonResponse);

		if (responseCode != 200)
		{
			GD.PrintErr("[HTTP] Request failed with code: ", responseCode);
			return;
		}

		try
		{
			var response = JsonSerializer.Deserialize<JsonElement>(jsonResponse);
			var globalState = GetNode("/root/GlobalState");

			// Scenario response
			if (response.TryGetProperty("place", out _))
			{
				GD.Print("[Scenario] Received scenario response.");
				_scenarioJson = response;

				string scenarioText = JsonSerializer.Serialize(_scenarioJson);
				globalState.Call("set_scenario", scenarioText);

				RequestCharacter(_currentRequestIndex);
				return;
			}

			// Character response
			if (response.TryGetProperty("name", out _))
			{
				GD.Print("[Character] Received character response.");
				_generatedCharacters.Add(response);

				string characterText = JsonSerializer.Serialize(response);
				globalState.Call("add_character", characterText);

				_currentRequestIndex++;
				
				_progressBar.Value = _currentRequestIndex;
				_progressLabel.Text = $"{_currentRequestIndex} / {_numCharactersToGenerate} characters generated";

				if (_currentRequestIndex < _numCharactersToGenerate)
				{
					CallDeferred(nameof(RequestCharacter), _currentRequestIndex);
				}
				else
				{
					GD.Print("[Game] All characters generated.");
					GetTree().ChangeSceneToFile("res://character_screen.tscn");
				}
				return;
			}

			GD.PrintErr("[Character] Unexpected response format.");
		}
		catch (Exception ex)
		{
			GD.PrintErr("[HTTP] JSON parse error: ", ex.Message);
		}
	}




	private void SaveScenarioToFile(JsonElement content)
	{
		string filename = "user://scenario.json";
		try
		{
			using var file = FileAccess.Open(filename, FileAccess.ModeFlags.Write);
			file.StoreString(content.ToString());
			GD.Print("[Scenario] Saved scenario to ", filename);
		}
		catch (Exception ex)
		{
			GD.PrintErr("[Scenario] Failed to save: ", ex.Message);
		}
	}

	private void SaveCharacterToFile(int index, string content)
	{
		string filename = $"user://character_{index + 1}.json";
		try
		{
			using var file = FileAccess.Open(filename, FileAccess.ModeFlags.Write);
			file.StoreString(content);
			GD.Print($"[Character] Saved to {filename}");
		}
		catch (Exception ex)
		{
			GD.PrintErr("[Character] Failed to save: ", ex.Message);
		}
	}

	private void CleanOldCharacterFiles()
	{
		var dir = DirAccess.Open("user://");
		if (dir == null)
		{
			GD.PrintErr("[Cleanup] Failed to open user://");
			return;
		}

		dir.ListDirBegin();
		string fileName;
		while ((fileName = dir.GetNext()) != "")
		{
			if (dir.CurrentIsDir()) continue;

			if (fileName.StartsWith("character_") && fileName.EndsWith(".json") || fileName == "scenario.json")
			{
				string path = $"user://{fileName}";
				var err = dir.Remove(path);
				if (err == Error.Ok)
					GD.Print($"[Cleanup] Deleted {path}");
				else
					GD.PrintErr($"[Cleanup] Failed to delete {path}: {err}");
			}
		}
		dir.ListDirEnd();
	}
	
	public void StartNewGame()
	{
		GD.Print("[Game] Restarting with same character count.");
		CallDeferred(nameof(OnGeneratePressed));
	}

}
