#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-151 installer
#endif
#define AppVersion "151.0"
[Setup]
AppId={{81858151-0151-4151-8151-202615180151
AppName=只打庄81858-151
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-151
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-151
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer151
OutputBaseFilename=ZhiDaZhuang81858-B-151-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-151.exe
[Files]
Source: "{#BuildRoot}\dist151\ZhiDaZhuang81858-B-151\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-151"; Filename: "{app}\ZhiDaZhuang81858-B-151.exe"
Name: "{autoprograms}\只打庄81858-151"; Filename: "{app}\ZhiDaZhuang81858-B-151.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-151.exe"; Description: "启动只打庄81858-151"; Flags: postinstall nowait skipifsilent
