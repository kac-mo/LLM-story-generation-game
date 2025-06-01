using Godot;
using System;
using System.Collections.Generic;
using System.Text.Json;
using System.Text;

public class CharacterData
{
	public string name { get; set; }
	public string occupation { get; set; }
	public int age { get; set; } 
	public string gender { get; set; }
	public string testimony { get; set; }
	public string visual_description { get; set; }
	public bool murderer { get; set; }
}

public class ScenarioData
{
	public string place { get; set; }
	public string tool { get; set; }
	public string time_of_death { get; set; }
	public string description { get; set; }
}

public partial class CharacterScreen : Control
{
	private RichTextLabel _characterText;
	private Button _leftButton;
	private Button _rightButton;
	private HBoxContainer _characterSelect;
	private Button _scenarioButton;
	private PopupPanel _scenarioPopup;
	private RichTextLabel _scenarioText;
	private Button _guessButton;
	private PopupPanel _guessPopup;
	private OptionButton _guessOption;
	private Button _confirmGuessButton;
	private PopupPanel _resultPopup;
	private Label _resultLabel;
	private Button _returnButton;
	private Button _replayButton;


	private List<CharacterData> _characterDescriptions = new();
	private int _currentIndex = 0;
	private List<bool> _isMurdererList = new();
	private ScenarioData _scenarioData;

	public override void _Ready()
	{
		_characterText = GetNode<RichTextLabel>("CharacterText");
		_leftButton = GetNode<Button>("LeftButton");
		_rightButton = GetNode<Button>("RightButton");
		_characterSelect = GetNode<HBoxContainer>("CharacterSelect");
		_scenarioButton = GetNode<Button>("ScenarioButton");
		_scenarioPopup = GetNode<PopupPanel>("ScenarioPopup");
		_scenarioText = _scenarioPopup.GetNode<RichTextLabel>("ScenarioText");
		_guessButton = GetNode<Button>("GuessButton");
		_guessPopup = GetNode<PopupPanel>("GuessPopup");
		_guessOption = _guessPopup.GetNode<OptionButton>("VBoxContainer/GuessOption");
		_confirmGuessButton = _guessPopup.GetNode<Button>("VBoxContainer/ConfirmGuessButton");
		_resultPopup = GetNode<PopupPanel>("ResultPopup");
		_resultLabel = _resultPopup.GetNode<Label>("VBoxContainer/ResultLabel");
		_returnButton = _resultPopup.GetNode<Button>("VBoxContainer/HBoxContainer/ReturnButton");
		_replayButton = _resultPopup.GetNode<Button>("VBoxContainer/HBoxContainer/ReplayButton");

		_returnButton.Pressed += OnReturnToMenu;
		_replayButton.Pressed += OnPlayAgain;


		_scenarioButton.Pressed += OnScenarioButtonPressed;
		_leftButton.Pressed += OnLeftPressed;
		_rightButton.Pressed += OnRightPressed;
		_guessButton.Pressed += OnGuessPressed;
		_confirmGuessButton.Pressed += OnConfirmGuessPressed;

		try
		{
			var globalState = GetNode<Node>("/root/GlobalState");
			string scenarioRaw = globalState.Call("get_scenario").AsString();


			_scenarioData = JsonSerializer.Deserialize<ScenarioData>(scenarioRaw);
		}
		catch (Exception e)
		{
			GD.PrintErr("[GlobalLoad] Failed to parse scenario: ", e.Message);
		}

		try
		{
			var globalState = GetNode("/root/GlobalState");
			var rawCharacters = globalState.Call("get_characters").AsGodotArray();


			foreach (var entry in rawCharacters)
			{
				var parsed = JsonSerializer.Deserialize<CharacterData>(entry.ToString());
				if (parsed != null)
				{
					_characterDescriptions.Add(parsed);
					_isMurdererList.Add(parsed.murderer);
				}
			}
		}
		catch (Exception e)
		{
			GD.PrintErr("[GlobalLoad] Failed to load character list: ", e.Message);
		}

		DisplayCurrentCharacter();
		CreateCharacterButtons();
	}

	private void LoadScenario()
	{
		string filePath = "user://scenario.json";
		try
		{
			if (FileAccess.FileExists(filePath))
			{
				using var file = FileAccess.Open(filePath, FileAccess.ModeFlags.Read);
				string content = file.GetAsText();
				_scenarioData = JsonSerializer.Deserialize<ScenarioData>(content);
			}
		}
		catch (Exception e)
		{
			GD.PrintErr("Error loading scenario.json: ", e.Message);
		}
	}

	private void LoadCharacterFiles()
	{
		var dir = DirAccess.Open("user://");
		if (dir == null)
		{
			GD.PrintErr("Couldn't open user:// to load characters.");
			return;
		}

		dir.ListDirBegin();
		string file;
		while ((file = dir.GetNext()) != "")
		{
			if (dir.CurrentIsDir()) continue;
			if (file.StartsWith("character_") && file.EndsWith(".json"))
			{
				var filePath = $"user://{file}";
				try
				{
					using var f = FileAccess.Open(filePath, FileAccess.ModeFlags.Read);
					string content = f.GetAsText();

					var character = JsonSerializer.Deserialize<CharacterData>(content);
					if (character != null)
					{
						_characterDescriptions.Add(character);
						_isMurdererList.Add(character.murderer);
					}
				}
				catch (Exception e)
				{
					GD.PrintErr($"Error loading character file {file}: {e.Message}");
				}
			}
		}
		dir.ListDirEnd();

		if (_characterDescriptions.Count == 0)
		{
			_characterText.Text = "No characters found.";
		}
		else
		{
			CreateCharacterButtons();
		}
	}

	private void DisplayCurrentCharacter()
	{
		if (_characterDescriptions.Count == 0 || _currentIndex >= _characterDescriptions.Count)
		{
			_characterText.Text = "No character data available.";
			return;
		}

		var character = _characterDescriptions[_currentIndex];

		string display = $"Name:\n{character.name}\n\n"
						+ $"Occupation:\n{character.occupation}\n\n"
						+ $"Age:\n{character.age}\n\n"
						+ $"Gender:\n{character.gender}\n\n"
						+ $"Visual Description:\n{character.visual_description}\n\n"
						+ $"Testimony:\n{character.testimony}\n\n";

		_characterText.Text = display;
	}

	private void OnLeftPressed()
	{
		if (_characterDescriptions.Count == 0) return;

		_currentIndex = (_currentIndex - 1 + _characterDescriptions.Count) % _characterDescriptions.Count;
		DisplayCurrentCharacter();
	}

	private void OnRightPressed()
	{
		if (_characterDescriptions.Count == 0) return;

		_currentIndex = (_currentIndex + 1) % _characterDescriptions.Count;
		DisplayCurrentCharacter();
	}

	private void CreateCharacterButtons()
	{
		foreach (var child in _characterSelect.GetChildren())
		{
			child.QueueFree();
		}

		for (int i = 0; i < _characterDescriptions.Count; i++)
		{
			int index = i;
			var button = new Button
			{
				Text = (i + 1).ToString(),
				CustomMinimumSize = new Vector2(40, 40)
			};

			button.Pressed += () =>
			{
				_currentIndex = index;
				DisplayCurrentCharacter();
			};

			_characterSelect.AddChild(button);
		}
	}

	private void OnScenarioButtonPressed()
	{
		if (_scenarioData == null)
		{
			_scenarioText.Text = "Scenario data is missing.";
		}
		else
		{
			_scenarioText.Text = $"Crime Scene:\n{_scenarioData.place}\n\n"
								+ $"Murder Weapon:\n{_scenarioData.tool}\n\n"
								+ $"Time of Death:\n{_scenarioData.time_of_death}\n\n"
								+ $"Description:\n{_scenarioData.description}\n\n";
		}

		_scenarioPopup.PopupCentered();
	}

	private void OnGuessPressed()
	{
		_guessOption.Clear();

		for (int i = 0; i < _characterDescriptions.Count; i++)
		{
			string name = _characterDescriptions[i].name ?? $"Unknown {i + 1}";
			_guessOption.AddItem(name, i);
		}


		_guessPopup.PopupCentered();
	}

	private void OnConfirmGuessPressed()
	{
		int selected = _guessOption.GetSelectedId();
		bool guessedCorrectly = _isMurdererList[selected];

		if (guessedCorrectly)
		{
			GD.Print("Correct! You found the murderer.");
			_guessPopup.Hide();
			ShowVictoryPopup("Correct! You found the murderer.");
		}
		else
		{
			GD.Print("Wrong guess. That's not the murderer.");
			_guessPopup.Hide();
			ShowMessage("Wrong guess. Try again!");
		}

	}
	
	private void ShowVictoryPopup(string message)
	{
		_resultLabel.Text = message;
		_resultPopup.PopupCentered();
	}


	private void ShowMessage(string text)
	{
		var popup = new AcceptDialog();
		AddChild(popup);
		popup.DialogText = text;
		popup.PopupCentered();
	}
	
	private void OnReturnToMenu()
	{
		GetTree().ChangeSceneToFile("res://main_menu.tscn");
	}

	private void OnPlayAgain()
	{
		GD.Print("[UI] Play Again pressed.");

		var resultPopup = GetNode<PopupPanel>("ResultPopup");
		resultPopup.Hide();

		var apiScene = GetTree().Root.GetNode("api_interaction");
		apiScene.Call("StartNewGame");
	}

}
