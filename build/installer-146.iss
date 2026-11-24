#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-146 installer
#endif
#define AppVersion "146.0"
[Setup]
AppId={{81858146-0146-4146-8146-202614680146
AppName=只打庄81858-146
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-146
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-146
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer146
OutputBaseFilename=ZhiDaZhuang81858-B-146-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-146.exe
[Files]
Source: "{#BuildRoot}\dist146\ZhiDaZhuang81858-B-146\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-146"; Filename: "{app}\ZhiDaZhuang81858-B-146.exe"
Name: "{autoprograms}\只打庄81858-146"; Filename: "{app}\ZhiDaZhuang81858-B-146.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-146.exe"; Description: "启动只打庄81858-146"; Flags: postinstall nowait skipifsilent
