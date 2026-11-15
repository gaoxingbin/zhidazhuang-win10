#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-P-71 installer
#endif
#define AppVersion "71.0"
[Setup]
AppId={{81858071-7171-4071-9071-202611140071}
AppName=只打闲81858-71
AppVersion={#AppVersion}
AppPublisher=只打闲81858
DefaultDirName={localappdata}\Programs\ZhiDaXian81858-P-71
UsePreviousAppDir=no
DefaultGroupName=只打闲81858-71
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer71
OutputBaseFilename=ZhiDaXian81858-P-71-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaXian81858-P-71.exe
[Files]
Source: "{#BuildRoot}\dist71\ZhiDaXian81858-P-71\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打闲81858-71"; Filename: "{app}\ZhiDaXian81858-P-71.exe"
Name: "{autoprograms}\只打闲81858-71"; Filename: "{app}\ZhiDaXian81858-P-71.exe"
[Run]
Filename: "{app}\ZhiDaXian81858-P-71.exe"; Description: "启动只打闲81858-71"; Flags: postinstall nowait skipifsilent
; Completely new application identity, binary name and installation directory.
; The original -59, -60, -61 -62 and -63 executables, databases, backups and shortcuts are never replaced.
; On first launch the Python startup_transfer makes a verified *copy* of the newest
; same-direction 63-or-prior database into 64's independently locked profile.
