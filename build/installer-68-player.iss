#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-P-68 installer
#endif
#define AppVersion "68.0"
[Setup]
AppId={{81858068-6868-6868-9068-202611140068}
AppName=只打闲81858-68
AppVersion={#AppVersion}
AppPublisher=只打闲81858
DefaultDirName={localappdata}\Programs\ZhiDaXian81858-P-68
UsePreviousAppDir=no
DefaultGroupName=只打闲81858-68
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer68
OutputBaseFilename=ZhiDaXian81858-P-68-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaXian81858-P-68.exe
[Files]
Source: "{#BuildRoot}\dist68\ZhiDaXian81858-P-68\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打闲81858-68"; Filename: "{app}\ZhiDaXian81858-P-68.exe"
Name: "{autoprograms}\只打闲81858-68"; Filename: "{app}\ZhiDaXian81858-P-68.exe"
[Run]
Filename: "{app}\ZhiDaXian81858-P-68.exe"; Description: "启动只打闲81858-68"; Flags: postinstall nowait skipifsilent
; Completely new application identity, binary name and installation directory.
; The original -59, -60, -61 -62 and -63 executables, databases, backups and shortcuts are never replaced.
; On first launch the Python startup_transfer makes a verified *copy* of the newest
; same-direction 63-or-prior database into 64's independently locked profile.
