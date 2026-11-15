#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-P-72 installer
#endif
#define AppVersion "72.0"
[Setup]
AppId={{81858072-7272-4072-9072-202611140072}
AppName=只打闲81858-72
AppVersion={#AppVersion}
AppPublisher=只打闲81858
DefaultDirName={localappdata}\Programs\ZhiDaXian81858-P-72
UsePreviousAppDir=no
DefaultGroupName=只打闲81858-72
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer72
OutputBaseFilename=ZhiDaXian81858-P-72-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaXian81858-P-72.exe
[Files]
Source: "{#BuildRoot}\dist72\ZhiDaXian81858-P-72\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打闲81858-72"; Filename: "{app}\ZhiDaXian81858-P-72.exe"
Name: "{autoprograms}\只打闲81858-72"; Filename: "{app}\ZhiDaXian81858-P-72.exe"
[Run]
Filename: "{app}\ZhiDaXian81858-P-72.exe"; Description: "启动只打闲81858-72"; Flags: postinstall nowait skipifsilent
; Completely new application identity, binary name and installation directory.
; The original -59, -60, -61 -62 and -63 executables, databases, backups and shortcuts are never replaced.
; On first launch the Python startup_transfer makes a verified *copy* of the newest
; same-direction 63-or-prior database into 64's independently locked profile.
