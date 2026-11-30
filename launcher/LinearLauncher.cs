// =============================================================================
// Linear — Harici Otomatik Başlatıcı (Linear.exe)
// =============================================================================
// Görev:
//   Kullanıcının terminali açıp manuel olarak:
//     1) Sanal ortam (.venv) oluşturma (yoksa),
//     2) .\.venv\Scripts\Activate.ps1 ile sanal ortamı etkinleştirme,
//     3) pip install -e . ile bağımlılıkları kurma (eksikse veya --reinstall ile),
//     4) python -m linear ile terminal uygulamasını başlatma
//   adımlarını tek tıkla otomatik gerçekleştiren bağımsız Windows .exe başlatıcısı.
//
// Mimari Not:
//   Projedeki diğer hiçbir dosyada değişiklik gerektirmez.
//   Yalnızca Windows'ta yerleşik .NET Framework (csc.exe) ile derlenir.
// =============================================================================

using System;
using System.Diagnostics;
using System.IO;
using System.Text;

namespace LinearLauncher
{
    internal static class Program
    {
        // =====================================================================
        // 1. GİRİŞ NOKTASI (MAIN)
        //    Tüm kurulum ve çalıştırma akışını sırayla koordine eder.
        // =====================================================================
        private static int Main(string[] args)
        {
            ConfigureConsole();

            bool forceReinstall = HasFlag(args, "--reinstall");
            bool checkOnly = HasFlag(args, "--check-only");

            try
            {
                // --- Adım 0: Proje kök dizinini (pyproject.toml) tespit et ---
                string projectDir = LocateProjectDirectory();
                if (projectDir == null)
                {
                    PrintError(
                        "Proje dizini (pyproject.toml) bulunamadı.\n" +
                        "Lütfen Linear.exe dosyasını 'Square-Matrix-Root-Calculator' klasörünün içine yerleştirin."
                    );
                    WaitBeforeExitIfInteractive();
                    return 1;
                }

                Console.WriteLine("============================================================");
                Console.WriteLine("  Linear — Doğrusal Denklem Çözücü (Otomatik Başlatıcı)");
                Console.WriteLine("============================================================");
                Console.WriteLine("Proje dizini: " + projectDir);
                Console.WriteLine();

                // --- Adım 1: .venv yoksa otomatik oluştur ---
                if (!EnsureVirtualEnvironment(projectDir))
                {
                    WaitBeforeExitIfInteractive();
                    return 1;
                }

                // --- Adım 2: Bağımlılıklar eksikse (veya --reinstall) pip install -e . çalıştır ---
                if (!EnsureDependenciesInstalled(projectDir, forceReinstall))
                {
                    WaitBeforeExitIfInteractive();
                    return 1;
                }

                // --- İsteğe bağlı doğrulama modu (--check-only) ---
                if (checkOnly)
                {
                    Console.WriteLine("[OK] Doğrulama tamamlandı: .venv etkinleştirme ve 'linear' paketi hazır.");
                    return 0;
                }

                // --- Adım 3: .\.venv\Scripts\Activate.ps1 + python -m linear çalıştır ---
                Console.WriteLine("[3/3] Uygulama başlatılıyor (.\\.venv\\Scripts\\Activate.ps1 -> python -m linear)...");
                int appExitCode = RunActivatedPowerShell(
                    projectDir,
                    "python -m linear",
                    captureOutput: false
                );

                if (appExitCode != 0)
                {
                    PrintError("Uygulama beklenmeyen bir hata koduyla kapandı (Çıkış kodu: " + appExitCode + ").");
                    WaitBeforeExitIfInteractive();
                }

                return appExitCode;
            }
            catch (Exception ex)
            {
                PrintError("Beklenmeyen başlatıcı hatası: " + ex.Message);
                WaitBeforeExitIfInteractive();
                return 1;
            }
        }

        // =====================================================================
        // 2. KONSOL VE UTF-8 YAPILANDIRMASI
        //    Türkçe karakterler ve matris çerçeve simgeleri için UTF-8 ayarlar.
        // =====================================================================
        private static void ConfigureConsole()
        {
            try
            {
                Console.Title = "Linear — Doğrusal Denklem Çözücü";
                Console.InputEncoding = new UTF8Encoding(false);
                Console.OutputEncoding = new UTF8Encoding(false);
            }
            catch
            {
                // Yönlendirilmiş (non-interactive) akışlarda konsol başlığı/encoding hatası yok sayılır.
            }
        }

        // =====================================================================
        // 3. PROJE DİZİNİ TESPİTİ
        //    Exe'nin bulunduğu klasörü, alt klasörü veya üst klasörü kontrol eder.
        // =====================================================================
        private static string LocateProjectDirectory()
        {
            string exeDir = AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\', '/');
            string cwd = Environment.CurrentDirectory.TrimEnd('\\', '/');
            DirectoryInfo parentInfo = Directory.GetParent(exeDir);

            string[] candidates = new[]
            {
                exeDir,
                Path.Combine(exeDir, "Square-Matrix-Root-Calculator"),
                parentInfo != null ? parentInfo.FullName : null,
                cwd,
                Path.Combine(cwd, "Square-Matrix-Root-Calculator")
            };

            foreach (string candidate in candidates)
            {
                if (!string.IsNullOrEmpty(candidate) &&
                    File.Exists(Path.Combine(candidate, "pyproject.toml")) &&
                    Directory.Exists(Path.Combine(candidate, "linear")))
                {
                    return candidate;
                }
            }

            return null;
        }

        // =====================================================================
        // 4. SANAL ORTAM (.venv) KONTROLÜ VE OTOMATİK OLUŞTURMA
        // =====================================================================
        private static bool EnsureVirtualEnvironment(string projectDir)
        {
            string activateScript = Path.Combine(projectDir, ".venv", "Scripts", "Activate.ps1");
            string venvPython = Path.Combine(projectDir, ".venv", "Scripts", "python.exe");

            if (File.Exists(activateScript) && File.Exists(venvPython))
            {
                Console.WriteLine("[1/3] Sanal ortam (.venv) zaten mevcut.");
                return true;
            }

            Console.WriteLine("[1/3] Sanal ortam (.venv) bulunamadı, otomatik oluşturuluyor...");

            // Sırayla py -3.14, py -3 ve python komutlarını dener.
            string[][] pythonCandidates = new[]
            {
                new[] { "py", "-3.14" },
                new[] { "py", "-3" },
                new[] { "python", "" }
            };

            foreach (string[] candidate in pythonCandidates)
            {
                string exe = candidate[0];
                string versionArg = candidate[1];
                string probeArgs = string.IsNullOrEmpty(versionArg) ? "--version" : versionArg + " --version";

                if (RunDirectCommand(projectDir, exe, probeArgs, suppressOutput: true) == 0)
                {
                    string venvArgs = string.IsNullOrEmpty(versionArg)
                        ? "-m venv .venv"
                        : versionArg + " -m venv .venv";

                    Console.WriteLine("      Kullanılan Python: " + exe + (string.IsNullOrEmpty(versionArg) ? "" : " " + versionArg));
                    int createExit = RunDirectCommand(projectDir, exe, venvArgs, suppressOutput: false);
                    if (createExit == 0 && File.Exists(activateScript) && File.Exists(venvPython))
                    {
                        Console.WriteLine("      Sanal ortam (.venv) başarıyla oluşturuldu.");
                        return true;
                    }
                }
            }

            PrintError(
                "Python 3.14+ bulunamadı veya .venv oluşturulamadı.\n" +
                "Lütfen sisteminizde Python 3.14 veya üzerinin kurulu olduğundan emin olun."
            );
            return false;
        }

        // =====================================================================
        // 5. BAĞIMLILIK KONTROLÜ VE KURULUM (pip install -e .)
        // =====================================================================
        private static bool EnsureDependenciesInstalled(string projectDir, bool forceReinstall)
        {
            if (!forceReinstall)
            {
                // Sanal ortamı etkinleştirerek hem textual hem de linear paketlerinin yüklü olup olmadığını test eder.
                int probeCode = RunActivatedPowerShell(
                    projectDir,
                    "python -c \"import textual, linear, linear.ui.views.cramer\"",
                    captureOutput: true
                );

                if (probeCode == 0)
                {
                    Console.WriteLine("[2/3] Gerekli bağımlılıklar (textual, linear) zaten kurulu.");
                    return true;
                }
            }

            Console.WriteLine("[2/3] Bağımlılıklar kuruluyor (.\\.venv\\Scripts\\Activate.ps1 -> pip install -e .)...");
            int installCode = RunActivatedPowerShell(
                projectDir,
                "pip install -e .",
                captureOutput: false
            );

            if (installCode != 0)
            {
                PrintError(
                    "Bağımlılık kurulumu ('pip install -e .') başarısız oldu (Çıkış kodu: " + installCode + ").\n" +
                    "İnternet bağlantınızı ve Python sürümünüzü (3.14+) kontrol edin."
                );
                return false;
            }

            Console.WriteLine("      Bağımlılıklar başarıyla kuruldu.");
            return true;
        }

        // =====================================================================
        // 6. POWERSHELL ÜZERİNDEN .venv ETKİNLEŞTİRME VE KOMUT ÇALIŞTIRMA
        //    README.md'deki `.\.venv\Scripts\Activate.ps1` komutunu birebir uygular.
        //    Türkçe yol karakterlerinden etkilenmemek için -EncodedCommand (UTF-16LE) kullanır.
        // =====================================================================
        private static int RunActivatedPowerShell(string workingDir, string commandAfterActivate, bool captureOutput)
        {
            string script =
                "$ErrorActionPreference = 'Stop'\n" +
                "try {\n" +
                "    [Console]::InputEncoding = [System.Text.UTF8Encoding]::new($false)\n" +
                "    [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)\n" +
                "} catch {}\n" +
                ". '.\\.venv\\Scripts\\Activate.ps1'\n" +
                commandAfterActivate + "\n" +
                "if ($null -ne $LASTEXITCODE) { exit $LASTEXITCODE }\n";

            string encoded = Convert.ToBase64String(Encoding.Unicode.GetBytes(script));

            ProcessStartInfo psi = new ProcessStartInfo
            {
                FileName = "powershell.exe",
                Arguments = "-NoProfile -ExecutionPolicy Bypass -EncodedCommand " + encoded,
                WorkingDirectory = workingDir,
                UseShellExecute = false,
                RedirectStandardOutput = captureOutput,
                RedirectStandardError = captureOutput
            };

            psi.EnvironmentVariables["PYTHONUTF8"] = "1";
            psi.EnvironmentVariables["PYTHONIOENCODING"] = "utf-8";

            using (Process proc = Process.Start(psi))
            {
                if (proc == null)
                {
                    return 1;
                }

                if (captureOutput)
                {
                    proc.BeginErrorReadLine();
                    proc.StandardOutput.ReadToEnd();
                }

                proc.WaitForExit();
                return proc.ExitCode;
            }
        }

        // =====================================================================
        // 7. DOĞRUDAN KOMUT ÇALIŞTIRMA YARDIMCISI (py / python tespiti için)
        // =====================================================================
        private static int RunDirectCommand(string workingDir, string fileName, string arguments, bool suppressOutput)
        {
            try
            {
                ProcessStartInfo psi = new ProcessStartInfo
                {
                    FileName = fileName,
                    Arguments = arguments,
                    WorkingDirectory = workingDir,
                    UseShellExecute = false,
                    RedirectStandardOutput = suppressOutput,
                    RedirectStandardError = suppressOutput
                };

                using (Process proc = Process.Start(psi))
                {
                    if (proc == null)
                    {
                        return 1;
                    }

                    if (suppressOutput)
                    {
                        proc.BeginErrorReadLine();
                        proc.StandardOutput.ReadToEnd();
                    }

                    proc.WaitForExit();
                    return proc.ExitCode;
                }
            }
            catch
            {
                return 1;
            }
        }

        // =====================================================================
        // 8. YARDIMCI METOTLAR (BAYRAK KONTROLÜ, HATA YAZDIRMA, BEKLEME)
        // =====================================================================
        private static bool HasFlag(string[] args, string flag)
        {
            foreach (string arg in args)
            {
                if (string.Equals(arg, flag, StringComparison.OrdinalIgnoreCase))
                {
                    return true;
                }
            }
            return false;
        }

        private static void PrintError(string message)
        {
            Console.WriteLine();
            Console.WriteLine("[HATA] " + message);
            Console.WriteLine();
        }

        private static void WaitBeforeExitIfInteractive()
        {
            try
            {
                if (!Console.IsInputRedirected)
                {
                    Console.WriteLine("Çıkmak için bir tuşa basın...");
                    Console.ReadKey(intercept: true);
                }
            }
            catch
            {
                // Etkileşimli olmayan ortamlarda bekleme atlanır.
            }
        }
    }
}
