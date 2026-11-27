#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-188 installer
#endif
#define AppVersion "188.0"
[Setup]
AppId={{81858188-0188-4188-8188-202618880188
AppName=只打庄81858-188
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-188
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-188
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer188
OutputBaseFilename=ZhiDaZhuang81858-B-188-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-188.exe
[Files]
Source: "{#BuildRoot}\dist188\ZhiDaZhuang81858-B-188\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-188"; Filename: "{app}\ZhiDaZhuang81858-B-188.exe"
Name: "{autoprograms}\只打庄81858-188"; Filename: "{app}\ZhiDaZhuang81858-B-188.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-188.exe"; Description: "启动只打庄81858-188"; Flags: postinstall nowait skipifsilent
