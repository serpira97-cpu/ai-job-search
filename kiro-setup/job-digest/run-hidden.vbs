' Runs run.cmd with no visible window
Set sh = CreateObject("WScript.Shell")
sh.Run """" & sh.ExpandEnvironmentStrings("%USERPROFILE%") & "\.kiro\job-digest\run.cmd""", 0, True
