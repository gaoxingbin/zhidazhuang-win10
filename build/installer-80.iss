#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-P-80 installer
#endif
#define AppVersion "80.0"
[Setup]
AppId={{81858080-8080-4080-8080-202611150082
AppName=只打闲81858-80
AppVersion={#AppVersion}
AppPublisher=只打闲81858
DefaultDirName={localappdata}\Programs\ZhiDaXian81858-P-80
UsePreviousAppDir=no
DefaultGroupName=只打闲81858-80
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer80
OutputBaseFilename=ZhiDaXian81858-P-80-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaXian81858-P-80.exe
[Files]
Source: "{#BuildRoot}\dist80\ZhiDaXian81858-P-80\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打闲81858-80"; Filename: "{app}\ZhiDaXian81858-P-80.exe"
Name: "{autoprograms}\只打闲81858-80"; Filename: "{app}\ZhiDaXian81858-P-80.exe"
[Run]
Filename: "{app}\ZhiDaXian81858-P-80.exe"; Description: "启动只打闲81858-80"; Flags: postinstall nowait skipifsilent
