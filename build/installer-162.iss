#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-162 installer
#endif
#define AppVersion "162.0"
[Setup]
AppId={{81858162-0162-4162-8162-202616280162
AppName=只打庄81858-162
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-162
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-162
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer162
OutputBaseFilename=ZhiDaZhuang81858-B-162-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-162.exe
[Files]
Source: "{#BuildRoot}\dist162\ZhiDaZhuang81858-B-162\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-162"; Filename: "{app}\ZhiDaZhuang81858-B-162.exe"
Name: "{autoprograms}\只打庄81858-162"; Filename: "{app}\ZhiDaZhuang81858-B-162.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-162.exe"; Description: "启动只打庄81858-162"; Flags: postinstall nowait skipifsilent
