#ifndef BuildRoot
 #error BuildRoot required
#endif
#ifndef Direction
 #define Direction "B"
#endif
#if Direction == "P"
 #define EditionName "只打闲81858-B9"
 #define Identity "C27E8185-4858-4300-9523-202610302502"
#else
 #define EditionName "只打庄81858-35"
 #define Identity "C27E8185-4858-4300-9523-202610302501"
#endif
[Setup]
AppId={{{#Identity}}
AppName={#EditionName}
#if Direction == "P"
AppVersion=0.34
#else
AppVersion=0.35
#endif
DefaultDirName={localappdata}\Programs\81858-{#Direction}-25
UsePreviousAppDir=no
DefaultGroupName={#EditionName}
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer
OutputBaseFilename={#EditionName}-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\81858.exe
[InstallDelete]
#if Direction == "P"
Type: files; Name: "{autodesktop}\\只打闲81858-B8.lnk"
Type: files; Name: "{autoprograms}\\只打闲81858-B8.lnk"
Type: files; Name: "{autodesktop}\\只打闲81858-B7.lnk"
Type: files; Name: "{autoprograms}\\只打闲81858-B7.lnk"
Type: files; Name: "{autodesktop}\\只打闲81858-B6.lnk"
Type: files; Name: "{autoprograms}\\只打闲81858-B6.lnk"
Type: files; Name: "{autodesktop}\\只打闲81858-B5.lnk"
Type: files; Name: "{autoprograms}\\只打闲81858-B5.lnk"
Type: files; Name: "{autodesktop}\\只打闲81858-B4.lnk"
Type: files; Name: "{autoprograms}\\只打闲81858-B4.lnk"
Type: files; Name: "{autodesktop}\\只打闲81858-B3.lnk"
Type: files; Name: "{autoprograms}\\只打闲81858-B3.lnk"
Type: files; Name: "{autodesktop}\\只打闲81858-B2.lnk"
Type: files; Name: "{autoprograms}\\只打闲81858-B2.lnk"
Type: files; Name: "{autodesktop}\\只打闲81858-B1.lnk"
Type: files; Name: "{autoprograms}\\只打闲81858-B1.lnk"
Type: files; Name: "{autodesktop}\\只打闲81858-B.lnk"
Type: files; Name: "{autoprograms}\\只打闲81858-B.lnk"
Type: files; Name: "{autodesktop}\\只打闲81858-25.lnk"
Type: files; Name: "{autoprograms}\\只打闲81858-25.lnk"
#else
Type: files; Name: "{autodesktop}\\只打庄81858-34.lnk"
Type: files; Name: "{autoprograms}\\只打庄81858-34.lnk"
Type: files; Name: "{autodesktop}\\只打庄81858-33.lnk"
Type: files; Name: "{autoprograms}\\只打庄81858-33.lnk"
Type: files; Name: "{autodesktop}\\只打庄81858-32.lnk"
Type: files; Name: "{autoprograms}\\只打庄81858-32.lnk"
Type: files; Name: "{autodesktop}\\只打庄81858-31.lnk"
Type: files; Name: "{autoprograms}\\只打庄81858-31.lnk"
Type: files; Name: "{autodesktop}\\只打庄81858-30.lnk"
Type: files; Name: "{autoprograms}\\只打庄81858-30.lnk"
Type: files; Name: "{autodesktop}\\只打庄81858-29.lnk"
Type: files; Name: "{autoprograms}\\只打庄81858-29.lnk"
Type: files; Name: "{autodesktop}\\只打庄81858-28.lnk"
Type: files; Name: "{autoprograms}\\只打庄81858-28.lnk"
Type: files; Name: "{autodesktop}\\只打庄81858-27.lnk"
Type: files; Name: "{autoprograms}\\只打庄81858-27.lnk"
Type: files; Name: "{autodesktop}\\只打庄81858-26.lnk"
Type: files; Name: "{autoprograms}\\只打庄81858-26.lnk"
Type: files; Name: "{autodesktop}\\只打庄81858-25.lnk"
Type: files; Name: "{autoprograms}\\只打庄81858-25.lnk"
#endif
[Files]
Source: "{#BuildRoot}\dist\81858\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\{#EditionName}"; Filename: "{app}\81858.exe"
Name: "{autoprograms}\{#EditionName}"; Filename: "{app}\81858.exe"
[Run]
Filename: "{app}\81858.exe"; Description: "启动{#EditionName}"; Flags: postinstall nowait skipifsilent


