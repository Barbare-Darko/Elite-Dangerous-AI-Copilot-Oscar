Set WshShell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
appDir = fso.GetParentFolderName(WScript.ScriptFullName)
pyw = appDir & "\.venv\Scripts\pythonw.exe"
If Not fso.FileExists(pyw) Then
    pyw = "pyw"
End If
WshShell.CurrentDirectory = appDir
WshShell.Run """" & pyw & """ """ & appDir & "\launcher_gui.py""", 0, False
