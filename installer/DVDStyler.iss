[Setup]
AppName=DVDStyler     
AppVerName=DVDStyler v3.2 
AppPublisher=Thüring IT-Consulting
AppPublisherURL=http://www.dvdstyler.org
AppSupportURL=http://www.dvdstyler.org
AppUpdatesURL=http://www.dvdstyler.org
DefaultDirName={pf}\DVDStyler
DefaultGroupName=DVDStyler
OutputBaseFilename=DVDStyler-3.2-win64
Compression=lzma
SolidCompression=yes
UninstallDisplayIcon={app}\bin\DVDStyler.exe  
PrivilegesRequired=admin
WizardSmallImageFile=dvdstyler.bmp
DisableWelcomePage=no
ChangesAssociations=yes
AllowNoIcons=yes
;LicenseFile=..\COPYING
InfoBeforeFile=Info.rtf
ArchitecturesAllowed=x64 
ArchitecturesInstallIn64BitMode=x64

[Languages]
Name: "ar"; MessagesFile: "Languages\Arabic.isl"
Name: "bg"; MessagesFile: "Languages\Bulgarian.isl"
Name: "ca"; MessagesFile: "compiler:Languages\Catalan.isl"
Name: "cs"; MessagesFile: "compiler:Languages\Czech.isl"  
Name: "da"; MessagesFile: "compiler:Languages\Danish.isl"
Name: "de"; MessagesFile: "compiler:Languages\German.isl"
Name: "el"; MessagesFile: "Languages\Greek.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "es_ar"; MessagesFile: "Languages\SpanishArg.isl"
Name: "eu"; MessagesFile: "Languages\Basque.isl"
Name: "fi"; MessagesFile: "compiler:Languages\Finnish.isl"
Name: "fr"; MessagesFile: "compiler:Languages\French.isl"
Name: "hu"; MessagesFile: "Languages\Hungarian.isl"
Name: "hy"; MessagesFile: "compiler:Languages\Armenian.isl"
Name: "it"; MessagesFile: "compiler:Languages\Italian.isl"
Name: "ja"; MessagesFile: "compiler:Languages\Japanese.isl"
Name: "ko"; MessagesFile: "Languages\Korean.isl"
Name: "mk"; MessagesFile: "Languages\Macedonian.isl"
Name: "nb"; MessagesFile: "compiler:Languages\Norwegian.isl"
Name: "nl"; MessagesFile: "compiler:Languages\Dutch.isl"
Name: "pl"; MessagesFile: "compiler:Languages\Polish.isl"
Name: "pt"; MessagesFile: "compiler:Languages\Portuguese.isl"
Name: "pt_BR"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
Name: "ro"; MessagesFile: "Languages\Romanian.isl"
Name: "ru"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "si"; MessagesFile: "Languages\Sinhala.islu"
Name: "sk"; MessagesFile: "Languages\Slovak.isl"
Name: "sl"; MessagesFile: "compiler:Languages\Slovenian.isl"
Name: "sr"; MessagesFile: "Languages\SerbianLatin.isl"
Name: "sv"; MessagesFile: "Languages\Swedish.isl"
Name: "tr"; MessagesFile: "compiler:Languages\Turkish.isl"
Name: "uk"; MessagesFile: "compiler:Languages\Ukrainian.isl"
Name: "vi"; MessagesFile: "Languages\Vietnamese.islu"
Name: "zh_CN"; MessagesFile: "Languages\ChineseSimp.isl"
Name: "zh_TW"; MessagesFile: "Languages\ChineseTrad.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}";
Name: "quicklaunchicon"; Description: "{cm:CreateQuickLaunchIcon}"; Flags: unchecked
Name: "associate"; Description: "{cm:AssocFileExtension,DVDStyler,dvds}";

[InstallDelete]
; designs of older versions, they would show up next to the current ones
Type: files; Name: "{app}\backgrounds\02_bi_domrep.jpg"
Type: files; Name: "{app}\backgrounds\03_creta.jpg"
Type: files; Name: "{app}\backgrounds\04_kiel_kanal.jpg"
Type: files; Name: "{app}\backgrounds\05_easyblue.jpg"
Type: files; Name: "{app}\backgrounds\10_turbulence_blue.jpg"
Type: files; Name: "{app}\backgrounds\11_turbulence_green.jpg"
Type: files; Name: "{app}\backgrounds\12_neon_blue.jpg"
Type: files; Name: "{app}\backgrounds\13_ocean.jpg"
Type: files; Name: "{app}\backgrounds\15_bordes_blue.jpg"
Type: files; Name: "{app}\backgrounds\16_bordes_green.jpg"
Type: files; Name: "{app}\backgrounds\20_blue.jpg"
Type: files; Name: "{app}\backgrounds\21_steel.jpg"
Type: files; Name: "{app}\backgrounds\22_gold.jpg"
Type: files; Name: "{app}\backgrounds\23_lava.jpg"
Type: files; Name: "{app}\backgrounds\30_brushed_aluminiun.jpg"
Type: files; Name: "{app}\backgrounds\31_texture_border.jpg"
Type: files; Name: "{app}\backgrounds\32_blue_fractal.jpg"
Type: files; Name: "{app}\backgrounds\40_swans.jpg"
Type: files; Name: "{app}\backgrounds\45_nevado.jpg"
Type: files; Name: "{app}\backgrounds\46_paisaje.jpg"
Type: files; Name: "{app}\backgrounds\Autumn1.png"
Type: files; Name: "{app}\backgrounds\Autumn2.png"
Type: files; Name: "{app}\backgrounds\Balloons.png"
Type: files; Name: "{app}\backgrounds\Cake.jpg"
Type: files; Name: "{app}\backgrounds\Camera.jpg"
Type: files; Name: "{app}\backgrounds\Christmas_L1.png"
Type: files; Name: "{app}\backgrounds\Christmas_L6.png"
Type: files; Name: "{app}\backgrounds\Fireworks.jpg"
Type: files; Name: "{app}\backgrounds\Heart.jpg"
Type: files; Name: "{app}\backgrounds\Landscape.png"
Type: files; Name: "{app}\backgrounds\MothersDay.jpg"
Type: files; Name: "{app}\backgrounds\SnowField.png"
Type: files; Name: "{app}\backgrounds\Sun.png"
Type: files; Name: "{app}\backgrounds\Winter.png"
Type: files; Name: "{app}\backgrounds\blue_treetops.jpg"
Type: files; Name: "{app}\backgrounds\dark_wedding.jpg"
Type: files; Name: "{app}\backgrounds\frosty_forest.jpg"
Type: files; Name: "{app}\backgrounds\green_trees.jpg"
Type: files; Name: "{app}\backgrounds\penguin.png"
Type: files; Name: "{app}\backgrounds\red_sky.jpg"
Type: files; Name: "{app}\backgrounds\wall.jpg"
Type: files; Name: "{app}\buttons\arrow-blue.xml"
Type: files; Name: "{app}\buttons\arrow-cool.xml"
Type: files; Name: "{app}\buttons\arrow-double.xml"
Type: files; Name: "{app}\buttons\arrow-gold.xml"
Type: files; Name: "{app}\buttons\arrow-green-double.xml"
Type: files; Name: "{app}\buttons\arrow-green.xml"
Type: files; Name: "{app}\buttons\arrow-mirror-left.xml"
Type: files; Name: "{app}\buttons\arrow-mirror-right.xml"
Type: files; Name: "{app}\buttons\arrow-red.xml"
Type: files; Name: "{app}\buttons\arrow-simple-v2.xml"
Type: files; Name: "{app}\buttons\arrow-star.xml"
Type: files; Name: "{app}\buttons\arrow-text-left.xml"
Type: files; Name: "{app}\buttons\arrow-text-right.xml"
Type: files; Name: "{app}\buttons\arrow.xml"
Type: files; Name: "{app}\buttons\arrow2.xml"
Type: files; Name: "{app}\buttons\arrow3.xml"
Type: files; Name: "{app}\buttons\arrow3d-left.xml"
Type: files; Name: "{app}\buttons\arrow3d-right.xml"
Type: files; Name: "{app}\buttons\cancel.xml"
Type: files; Name: "{app}\buttons\cancel2.xml"
Type: files; Name: "{app}\buttons\circle-outline.xml"
Type: files; Name: "{app}\buttons\circle.xml"
Type: files; Name: "{app}\buttons\dotted-frame.xml"
Type: files; Name: "{app}\buttons\ellipse-v2.xml"
Type: files; Name: "{app}\buttons\frame-text.xml"
Type: files; Name: "{app}\buttons\frame-v2.xml"
Type: files; Name: "{app}\buttons\gear.xml"
Type: files; Name: "{app}\buttons\glow_arrow.xml"
Type: files; Name: "{app}\buttons\gold-frame-v2.xml"
Type: files; Name: "{app}\buttons\hand-left.xml"
Type: files; Name: "{app}\buttons\hand-right.xml"
Type: files; Name: "{app}\buttons\home-moon.xml"
Type: files; Name: "{app}\buttons\home-v2.xml"
Type: files; Name: "{app}\buttons\maroon-frame.xml"
Type: files; Name: "{app}\buttons\movie.xml"
Type: files; Name: "{app}\buttons\ok.xml"
Type: files; Name: "{app}\buttons\ok2.xml"
Type: files; Name: "{app}\buttons\painting_frame.xml"
Type: files; Name: "{app}\buttons\pill-opacity.xml"
Type: files; Name: "{app}\buttons\pill-stroke.xml"
Type: files; Name: "{app}\buttons\pill.xml"
Type: files; Name: "{app}\buttons\pill2.xml"
Type: files; Name: "{app}\buttons\pill3.xml"
Type: files; Name: "{app}\buttons\settings.xml"
Type: files; Name: "{app}\buttons\star-frame.xml"
Type: files; Name: "{app}\buttons\star.xml"
Type: files; Name: "{app}\buttons\sticky_note.xml"
Type: files; Name: "{app}\buttons\stone.xml"
Type: files; Name: "{app}\buttons\text-circle-v2.xml"
Type: files; Name: "{app}\buttons\text-square-v2.xml"
Type: files; Name: "{app}\buttons\text-underlined-v3.xml"
Type: files; Name: "{app}\buttons\text-v3.xml"
Type: files; Name: "{app}\templates\Basic\Wall.dvdt"
Type: files; Name: "{app}\templates\Basic\Wall.png"
Type: files; Name: "{app}\templates\Basic\blue.dvdt"
Type: files; Name: "{app}\templates\Basic\blue.png"
Type: files; Name: "{app}\templates\Basic\blueWS.dvdt"
Type: files; Name: "{app}\templates\Basic\blueWS.png"
Type: files; Name: "{app}\templates\Basic\frameText.dvdt"
Type: files; Name: "{app}\templates\Basic\frameText.png"
Type: files; Name: "{app}\templates\Basic\frameTextAuto.dvdt"
Type: files; Name: "{app}\templates\Basic\frameTextAuto.png"
Type: files; Name: "{app}\templates\Basic\frameTextAutoWS.dvdt"
Type: files; Name: "{app}\templates\Basic\frameTextAutoWS.png"
Type: files; Name: "{app}\templates\Basic\frameTextWS.dvdt"
Type: files; Name: "{app}\templates\Basic\frameTextWS.png"
Type: files; Name: "{app}\templates\Basic\neon.dvdt"
Type: files; Name: "{app}\templates\Basic\neon.png"
Type: files; Name: "{app}\templates\Basic\neonWS.dvdt"
Type: files; Name: "{app}\templates\Basic\neonWS.png"
Type: files; Name: "{app}\templates\Basic\ocean.dvdt"
Type: files; Name: "{app}\templates\Basic\ocean.png"
Type: files; Name: "{app}\templates\Basic\oceanWS.dvdt"
Type: files; Name: "{app}\templates\Basic\oceanWS.png"
Type: files; Name: "{app}\templates\Basic\textAuto1.dvdt"
Type: files; Name: "{app}\templates\Basic\textAuto1.png"
Type: files; Name: "{app}\templates\Basic\textAuto1WS.dvdt"
Type: files; Name: "{app}\templates\Basic\textAuto1WS.png"
Type: files; Name: "{app}\templates\Basic\turbulence.dvdt"
Type: files; Name: "{app}\templates\Basic\turbulence.png"
Type: files; Name: "{app}\templates\Basic\turbulenceWS.dvdt"
Type: files; Name: "{app}\templates\Basic\turbulenceWS.png"
Type: files; Name: "{app}\templates\Birthday\Balloons.dvdt"
Type: files; Name: "{app}\templates\Birthday\Balloons.png"
Type: files; Name: "{app}\templates\Birthday\BalloonsWS.dvdt"
Type: files; Name: "{app}\templates\Birthday\BalloonsWS.png"
Type: files; Name: "{app}\templates\Birthday\Cake.dvdt"
Type: files; Name: "{app}\templates\Birthday\Cake.png"
Type: files; Name: "{app}\templates\Birthday\CakeWS.dvdt"
Type: files; Name: "{app}\templates\Birthday\CakeWS.png"
Type: files; Name: "{app}\templates\Christmas\ChristmasL1.dvdt"
Type: files; Name: "{app}\templates\Christmas\ChristmasL1.png"
Type: files; Name: "{app}\templates\Christmas\ChristmasL1WS.dvdt"
Type: files; Name: "{app}\templates\Christmas\ChristmasL1WS.png"
Type: files; Name: "{app}\templates\Christmas\ChristmasL6.dvdt"
Type: files; Name: "{app}\templates\Christmas\ChristmasL6.png"
Type: files; Name: "{app}\templates\Christmas\ChristmasL6WS.dvdt"
Type: files; Name: "{app}\templates\Christmas\ChristmasL6WS.png"
Type: files; Name: "{app}\templates\Christmas\Fireworks.dvdt"
Type: files; Name: "{app}\templates\Christmas\Fireworks.png"
Type: files; Name: "{app}\templates\Christmas\FireworksWS.dvdt"
Type: files; Name: "{app}\templates\Christmas\FireworksWS.png"
Type: files; Name: "{app}\templates\Love\heart.dvdt"
Type: files; Name: "{app}\templates\Love\heart.png"
Type: files; Name: "{app}\templates\Love\heartWS.dvdt"
Type: files; Name: "{app}\templates\Love\heartWS.png"
Type: files; Name: "{app}\templates\Love\mothersDay.dvdt"
Type: files; Name: "{app}\templates\Love\mothersDay.png"
Type: files; Name: "{app}\templates\Love\mothersDayWS.dvdt"
Type: files; Name: "{app}\templates\Love\mothersDayWS.png"
Type: files; Name: "{app}\templates\Miscellaneous\BlueFractal.dvdt"
Type: files; Name: "{app}\templates\Miscellaneous\BlueFractal.png"
Type: files; Name: "{app}\templates\Miscellaneous\Penguin.dvdt"
Type: files; Name: "{app}\templates\Miscellaneous\Penguin.png"
Type: files; Name: "{app}\templates\Miscellaneous\RedSky.dvdt"
Type: files; Name: "{app}\templates\Miscellaneous\RedSky.png"
Type: files; Name: "{app}\templates\Nature\BlueTreetops.dvdt"
Type: files; Name: "{app}\templates\Nature\BlueTreetops.png"
Type: files; Name: "{app}\templates\Nature\FrostyForest.dvdt"
Type: files; Name: "{app}\templates\Nature\FrostyForest.png"
Type: files; Name: "{app}\templates\Nature\GreenTrees.dvdt"
Type: files; Name: "{app}\templates\Nature\GreenTrees.png"
Type: files; Name: "{app}\templates\Seasons\Autumn.dvdt"
Type: files; Name: "{app}\templates\Seasons\Autumn.png"
Type: files; Name: "{app}\templates\Seasons\Autumn2.dvdt"
Type: files; Name: "{app}\templates\Seasons\Autumn2.png"
Type: files; Name: "{app}\templates\Seasons\AutumnWS.dvdt"
Type: files; Name: "{app}\templates\Seasons\AutumnWS.png"
Type: files; Name: "{app}\templates\Seasons\Landscape.dvdt"
Type: files; Name: "{app}\templates\Seasons\Landscape.png"
Type: files; Name: "{app}\templates\Seasons\LandscapeWS.dvdt"
Type: files; Name: "{app}\templates\Seasons\LandscapeWS.png"
Type: files; Name: "{app}\templates\Seasons\SnowField.dvdt"
Type: files; Name: "{app}\templates\Seasons\SnowField.png"
Type: files; Name: "{app}\templates\Seasons\SnowFieldWS.dvdt"
Type: files; Name: "{app}\templates\Seasons\SnowFieldWS.png"
Type: files; Name: "{app}\templates\Seasons\Sun.dvdt"
Type: files; Name: "{app}\templates\Seasons\Sun.png"
Type: files; Name: "{app}\templates\Seasons\Winter.dvdt"
Type: files; Name: "{app}\templates\Seasons\Winter.png"
Type: files; Name: "{app}\templates\Travel\Camera.dvdt"
Type: files; Name: "{app}\templates\Travel\Camera.png"
Type: files; Name: "{app}\templates\Travel\CameraWS.dvdt"
Type: files; Name: "{app}\templates\Travel\CameraWS.png"
Type: files; Name: "{app}\templates\Travel\travel.dvdt"
Type: files; Name: "{app}\templates\Travel\travel.png"
Type: files; Name: "{app}\templates\Travel\travelWS.dvdt"
Type: files; Name: "{app}\templates\Travel\travelWS.png"
Type: files; Name: "{app}\templates\Wedding\DarkWedding.dvdt"
Type: files; Name: "{app}\templates\Wedding\DarkWedding.png"

[Files]
Source: "..\src\*.exe"; DestDir: "{app}\bin"; Flags: ignoreversion
Source: "..\src\*.dll"; DestDir: "{app}\bin"; Flags: ignoreversion 
Source: "..\src\fonts.conf"; DestDir: "{app}\bin"; Flags: ignoreversion
Source: "..\src\*.bat"; DestDir: "{app}\bin"; Flags: ignoreversion 
Source: "..\src\ff_vbr.*"; DestDir: "{app}\bin"; Flags: ignoreversion
Source: "..\src\*.txt"; DestDir: "{app}\bin"; Flags: ignoreversion
Source: "..\src\German\*.*"; DestDir: "{app}\bin\German"; Flags: ignoreversion
Source: "..\backgrounds\*.jpg"; DestDir: "{app}\backgrounds"; Flags: ignoreversion
Source: "..\backgrounds\deprecated\*.jpg"; DestDir: "{app}\backgrounds\deprecated"; Flags: ignoreversion
Source: "..\backgrounds\deprecated\*.png"; DestDir: "{app}\backgrounds\deprecated"; Flags: ignoreversion
Source: "..\buttons\*.xml"; DestDir: "{app}\buttons"; Flags: ignoreversion
Source: "..\buttons\deprecated\*.xml"; DestDir: "{app}\buttons\deprecated"; Flags: ignoreversion
Source: "..\buttons\*.lst"; DestDir: "{app}\buttons"; Flags: ignoreversion
Source: "..\objects\*.xml"; DestDir: "{app}\objects"; Flags: ignoreversion
Source: "..\objects\deprecated\*.xml"; DestDir: "{app}\objects\deprecated"; Flags: ignoreversion
Source: "..\templates\Basic\*.png"; DestDir: "{app}\templates\Basic"; Flags: ignoreversion
Source: "..\templates\Basic\*.dvdt"; DestDir: "{app}\templates\Basic"; Flags: ignoreversion
Source: "..\templates\Birthday\*.png"; DestDir: "{app}\templates\Birthday"; Flags: ignoreversion
Source: "..\templates\Birthday\*.dvdt"; DestDir: "{app}\templates\Birthday"; Flags: ignoreversion
Source: "..\templates\Christmas\*.png"; DestDir: "{app}\templates\Christmas"; Flags: ignoreversion
Source: "..\templates\Christmas\*.dvdt"; DestDir: "{app}\templates\Christmas"; Flags: ignoreversion
Source: "..\templates\Love\*.png"; DestDir: "{app}\templates\Love"; Flags: ignoreversion
Source: "..\templates\Love\*.dvdt"; DestDir: "{app}\templates\Love"; Flags: ignoreversion
Source: "..\templates\Miscellaneous\*.png"; DestDir: "{app}\templates\Miscellaneous"; Flags: ignoreversion
Source: "..\templates\Miscellaneous\*.dvdt"; DestDir: "{app}\templates\Miscellaneous"; Flags: ignoreversion
Source: "..\templates\Nature\*.png"; DestDir: "{app}\templates\Nature"; Flags: ignoreversion
Source: "..\templates\Nature\*.dvdt"; DestDir: "{app}\templates\Nature"; Flags: ignoreversion
Source: "..\templates\Pop\*.png"; DestDir: "{app}\templates\Pop"; Flags: ignoreversion
Source: "..\templates\Pop\*.dvdt"; DestDir: "{app}\templates\Pop"; Flags: ignoreversion
Source: "..\templates\Seasons\*.png"; DestDir: "{app}\templates\Seasons"; Flags: ignoreversion
Source: "..\templates\Seasons\*.dvdt"; DestDir: "{app}\templates\Seasons"; Flags: ignoreversion
Source: "..\templates\Travel\*.png"; DestDir: "{app}\templates\Travel"; Flags: ignoreversion
Source: "..\templates\Travel\*.dvdt"; DestDir: "{app}\templates\Travel"; Flags: ignoreversion
Source: "..\templates\Wedding\*.png"; DestDir: "{app}\templates\Wedding"; Flags: ignoreversion
Source: "..\templates\Wedding\*.dvdt"; DestDir: "{app}\templates\Wedding"; Flags: ignoreversion
Source: "..\transitions\*.xml"; DestDir: "{app}\transitions"; Flags: ignoreversion
Source: "..\transitions\*.png"; DestDir: "{app}\transitions"; Flags: ignoreversion
Source: "..\data\*.mpg"; DestDir: "{app}\data"; Flags: ignoreversion
Source: "..\data\*.rgb"; DestDir: "{app}\data"; Flags: ignoreversion
Source: "..\docs\help_*.zip"; DestDir: "{app}\docs"; Flags: ignoreversion
Source: "..\COPYING"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\ChangeLog"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\README"; DestDir: "{app}"; Flags: ignoreversion

Source: "..\locale\ar\*"; DestDir: "{app}\locale\ar"; Flags: ignoreversion
Source: "..\locale\bg\*"; DestDir: "{app}\locale\bg"; Flags: ignoreversion
Source: "..\locale\ca\*"; DestDir: "{app}\locale\ca"; Flags: ignoreversion
Source: "..\locale\cs\*"; DestDir: "{app}\locale\cs"; Flags: ignoreversion
Source: "..\locale\da\*"; DestDir: "{app}\locale\da"; Flags: ignoreversion
Source: "..\locale\de\*"; DestDir: "{app}\locale\de"; Flags: ignoreversion
Source: "..\locale\el\*"; DestDir: "{app}\locale\el"; Flags: ignoreversion
Source: "..\locale\es\*"; DestDir: "{app}\locale\es"; Flags: ignoreversion 
Source: "..\locale\es_ar\*"; DestDir: "{app}\locale\es_ar"; Flags: ignoreversion
Source: "..\locale\eu\*"; DestDir: "{app}\locale\eu"; Flags: ignoreversion
Source: "..\locale\fi\*"; DestDir: "{app}\locale\fi"; Flags: ignoreversion
Source: "..\locale\fr\*"; DestDir: "{app}\locale\fr"; Flags: ignoreversion
Source: "..\locale\hu\*"; DestDir: "{app}\locale\hu"; Flags: ignoreversion
Source: "..\locale\hy\*"; DestDir: "{app}\locale\hy"; Flags: ignoreversion
Source: "..\locale\it\*"; DestDir: "{app}\locale\it"; Flags: ignoreversion
Source: "..\locale\ja\*"; DestDir: "{app}\locale\ja"; Flags: ignoreversion
Source: "..\locale\ko\*"; DestDir: "{app}\locale\ko"; Flags: ignoreversion
Source: "..\locale\mk\*"; DestDir: "{app}\locale\mk"; Flags: ignoreversion
Source: "..\locale\nb\*"; DestDir: "{app}\locale\nb"; Flags: ignoreversion
Source: "..\locale\nl\*"; DestDir: "{app}\locale\nl"; Flags: ignoreversion
Source: "..\locale\pl\*"; DestDir: "{app}\locale\pl"; Flags: ignoreversion
Source: "..\locale\pt\*"; DestDir: "{app}\locale\pt"; Flags: ignoreversion
Source: "..\locale\pt_BR\*"; DestDir: "{app}\locale\pt_BR"; Flags: ignoreversion
Source: "..\locale\ro\*"; DestDir: "{app}\locale\ro"; Flags: ignoreversion
Source: "..\locale\ru\*"; DestDir: "{app}\locale\ru"; Flags: ignoreversion
Source: "..\locale\si\*"; DestDir: "{app}\locale\si"; Flags: ignoreversion
Source: "..\locale\sk\*"; DestDir: "{app}\locale\sk"; Flags: ignoreversion
Source: "..\locale\sl\*"; DestDir: "{app}\locale\sl"; Flags: ignoreversion
Source: "..\locale\sr\*"; DestDir: "{app}\locale\sr"; Flags: ignoreversion
Source: "..\locale\sv\*"; DestDir: "{app}\locale\sv"; Flags: ignoreversion
Source: "..\locale\tr\*"; DestDir: "{app}\locale\tr"; Flags: ignoreversion
Source: "..\locale\uk\*"; DestDir: "{app}\locale\uk"; Flags: ignoreversion
Source: "..\locale\uz\*"; DestDir: "{app}\locale\uz"; Flags: ignoreversion
Source: "..\locale\vi\*"; DestDir: "{app}\locale\vi"; Flags: ignoreversion
Source: "..\locale\zh_CN\*"; DestDir: "{app}\locale\zh_CN"; Flags: ignoreversion
Source: "..\locale\zh_TW\*"; DestDir: "{app}\locale\zh_TW"; Flags: ignoreversion

[Icons]
Name: "{group}\DVDStyler"; Filename: "{app}\bin\DVDStyler.exe"
Name: "{group}\{cm:ProgramOnTheWeb,DVDStyler}"; Filename: "http://www.dvdstyler.org/"
Name: "{group}\{cm:UninstallProgram,DVDStyler}"; Filename: "{uninstallexe}"
Name: "{userdesktop}\DVDStyler"; Filename: "{app}\bin\DVDStyler.exe"; Tasks: desktopicon
Name: "{userappdata}\Microsoft\Internet Explorer\Quick Launch\DVDStyler"; Filename: "{app}\bin\DVDStyler.exe"; Tasks: quicklaunchicon

[Registry]
Root: HKCU; Subkey: "Software\DVDStyler"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\DVDStyler\Interface"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\DVDStyler\Interface"; ValueType: string; ValueName: "LanguageCode"; ValueData: {language}
Root: HKCR; Subkey: ".dvds"; ValueType: string; ValueName: ""; ValueData: "DVDStyler.Project"; Flags: uninsdeletevalue; Check: IsTaskSelected('associate');
Root: HKCR; Subkey: "DVDStyler.Project"; ValueType: string; ValueName: ""; ValueData: "DVDStyler Project"; Flags: uninsdeletekey; Check: IsTaskSelected('associate');
Root: HKCR; Subkey: "DVDStyler.Project\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\bin\DVDStyler.exe,0"; Check: IsTaskSelected('associate');
Root: HKCR; Subkey: "DVDStyler.Project\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\bin\DVDStyler.exe"" ""%1"""; Check: IsTaskSelected('associate');
Root: HKCR; Subkey: ".dvdt"; ValueType: string; ValueName: ""; ValueData: "DVDStyler.Template"; Flags: uninsdeletevalue; Check: IsTaskSelected('associate');
Root: HKCR; Subkey: "DVDStyler.Template"; ValueType: string; ValueName: ""; ValueData: "DVDStyler Template"; Flags: uninsdeletekey; Check: IsTaskSelected('associate');
Root: HKCR; Subkey: "DVDStyler.Template\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\bin\DVDStyler.exe,0"; Check: IsTaskSelected('associate');
Root: HKCR; Subkey: "DVDStyler.Template\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\bin\DVDStyler.exe"" ""%1"""; Check: IsTaskSelected('associate');

[Run]
Filename: "{app}\bin\DVDStyler.exe"; Description: "{cm:LaunchProgram,DVDStyler}"; Flags: nowait postinstall skipifsilent
