#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-P-67 installer
#endif
#define AppVersion "67.0"
[Setup]
AppId={{81858067-6767-6767-9067-202611140067}
AppName=只打闲81858-67
AppVersion={#AppVersion}
AppPublisher=只打闲81858
DefaultDirName={localappdata}\Programs\ZhiDaXian81858-P-67
UsePreviousAppDir=no
DefaultGroupName=只打闲81858-67
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer67
OutputBaseFilename=ZhiDaXian81858-P-67-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaXian81858-P-67.exe
[Files]
Source: "{#BuildRoot}\dist67\ZhiDaXian81858-P-67\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打闲81858-67"; Filename: "{app}\ZhiDaXian81858-P-67.exe"
Name: "{autoprograms}\只打闲81858-67"; Filename: "{app}\ZhiDaXian81858-P-67.exe"
[Run]
Filename: "{app}\ZhiDaXian81858-P-67.exe"; Description: "启动只打闲81858-67"; Flags: postinstall nowait skipifsilent
; Completely new application identity, binary name and installation directory.
; The original -59, -60, -61 -62 and -63 executables, databases, backups and shortcuts are never replaced.
; On first launch the Python startup_transfer makes a verified *copy* of the newest
; same-direction 63-or-prior database into 64's independently locked profile.
