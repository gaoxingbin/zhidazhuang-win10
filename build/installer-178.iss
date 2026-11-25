#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-178 installer
#endif
#define AppVersion "178.0"
[Setup]
AppId={{81858178-0178-4178-8178-202617880178
AppName=只打庄81858-178
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-178
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-178
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer178
OutputBaseFilename=ZhiDaZhuang81858-B-178-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-178.exe
[Files]
Source: "{#BuildRoot}\dist178\ZhiDaZhuang81858-B-178\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-178"; Filename: "{app}\ZhiDaZhuang81858-B-178.exe"
Name: "{autoprograms}\只打庄81858-178"; Filename: "{app}\ZhiDaZhuang81858-B-178.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-178.exe"; Description: "启动只打庄81858-178"; Flags: postinstall nowait skipifsilent
