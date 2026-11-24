#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-157 installer
#endif
#define AppVersion "157.0"
[Setup]
AppId={{81858157-0157-4157-8157-202615780157
AppName=只打庄81858-157
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-157
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-157
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer157
OutputBaseFilename=ZhiDaZhuang81858-B-157-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-157.exe
[Files]
Source: "{#BuildRoot}\dist157\ZhiDaZhuang81858-B-157\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-157"; Filename: "{app}\ZhiDaZhuang81858-B-157.exe"
Name: "{autoprograms}\只打庄81858-157"; Filename: "{app}\ZhiDaZhuang81858-B-157.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-157.exe"; Description: "启动只打庄81858-157"; Flags: postinstall nowait skipifsilent
