Summary:        Software package for the Randon number generation & testing
Name:           practrand
Version:        0.96
Release:        6%{?dist}
# Upstream 0.951 means 0.95.1, and RPM version comparison sorts
# 0.951 above 0.96. The epoch is required for 0.96 to be an upgrade.
# Never remove it.
Epoch:          1
# Automatically converted from old format: CC0 - review is highly recommended.
License:        CC0-1.0
URL:            https://sourceforge.net/projects/pracrand/
# Upstream has no version control, so this is the official PractRand 0.96
# release (https://sourceforge.net/projects/pracrand/files/PractRand_0.96.zip/download)
# plus packaging bits (build, man page examples) and test-suite fixes
# backported from https://github.com/planet36/PractRand (see the changelog)
# refs/tags/ disambiguates from the same-named git branch
Source0:        https://github.com/jirka-h/PractRand/archive/refs/tags/%{version}/PractRand-%{version}.tar.gz
BuildRequires:  gcc-c++, help2man, valgrind, dos2unix, sed

%description
Software package for the Random number generation & testing.
A suite of statistical tests for fast PRNGs. Multithreaded for speed,
command-line tools for automation, no upper limit on data size.
A variety of C++ pseudo-random number generators with well-designed
interfaces aimed at practical uses, not just research.

Features:
  * A convenient & powerful interface to RNG algorithms
  * A variety of fast high quality RNG algorithms
  * Fast & effective statistical tests for RNGs

%prep
#Create %%{name}-%%{version} directory and unpack Source0
%setup -q -n PractRand-%{version}
dos2unix doc/*

%ifarch s390x
sed -i.bak --regexp-extended -e 's&^(#define PRACTRAND_TARGET_IS_LITTLE_ENDIAN 1)&//\1&g'  -e 's&^/+(#define PRACTRAND_TARGET_IS_BIG_ENDIAN 1)&\1&g' include/PractRand/config.h
%endif

%build
%set_build_flags

#Make sure to use -g to get debuginfo
#Upstream sources don't contain working Makefile at the moment. It's planned for the next release.
g++ %{build_cxxflags} -c src/*.cpp src/RNGs/*.cpp src/RNGs/other/*.cpp -I include -std=c++11 -O3 -g
g++ %{build_cxxflags} -o practrand-RNG_test tools/RNG_test.cpp *o -I include -I tools -pthread -std=c++11 -O3 -g %{build_ldflags}
g++ %{build_cxxflags} -o practrand-RNG_output tools/RNG_output.cpp *o -I include -I tools -pthread -std=c++11 -O3 -g %{build_ldflags}
g++ %{build_cxxflags} -o practrand-RNG_benchmark tools/RNG_benchmark.cpp *o -I include -I tools -pthread -std=c++11 -O3 -g %{build_ldflags}

help2man --no-info --no-discard-stderr --include=doc/practrand-RNG_test.examples ./practrand-RNG_test > practrand-RNG_test.1
help2man --no-info --no-discard-stderr ./practrand-RNG_output > practrand-RNG_output.1
help2man --no-info --no-discard-stderr ./practrand-RNG_benchmark > practrand-RNG_benchmark.1

%check
./practrand-RNG_test jsf64 -tlmax 512M
./practrand-RNG_output jsf64 536870912 | ./practrand-RNG_test stdin32 -tlmax 512M
# RNGs new in 0.96
./practrand-RNG_test mrsf64 -tlmax 256M
./practrand-RNG_test mrc64 -tlmax 256M
# RNG expression syntax new in 0.96
./practrand-RNG_test "xor(jsf32,AddToSeed(jsf32,1))" -tlmax 64M
./practrand-RNG_benchmark

%install
mkdir -p %{buildroot}%{_docdir}/%{name}
mv doc/license.txt .

mkdir -p %{buildroot}%{_mandir}/man1
install -Dp -m0644 practrand-RNG_*1 %{buildroot}%{_mandir}/man1

mkdir -p  %{buildroot}%{_bindir}
install -Dp -m0755 practrand-RNG_test practrand-RNG_output practrand-RNG_benchmark %{buildroot}%{_bindir}


%files
%license license.txt
%doc doc/
%{_mandir}/man1/*
%{_bindir}/*

%changelog
* Wed Dec 23 2026 Jirka Hladky <hladky.jiri@gmail.com> - 1:0.96-6
- Add Epoch: 1: upstream 0.951 means 0.95.1 and RPM sorts 0.951
  above 0.96, so the epoch is required for 0.96 to be offered as
  an upgrade (rpmdeplint check/upgrade on EPEL 10.3)
* Wed Dec 23 2026 Jirka Hladky <hladky.jiri@gmail.com> - 0.96-5
- Document multithreaded behavior and thread-count selection in
  practrand-RNG_test --help: worker threads are fixed by the test set,
  results match single-threaded mode at the same length, and
  data-based checkpoints give machine-independent logs

* Wed Dec 23 2026 Jirka Hladky <hladky.jiri@gmail.com> - 0.96-4
- Explain the light-weight vs polymorphic benchmark columns in
  practrand-RNG_benchmark --help

* Wed Dec 23 2026 Jirka Hladky <hladky.jiri@gmail.com> - 0.96-3
- Expanded --help output of practrand-RNG_output and
  practrand-RNG_benchmark, so the generated man pages now document the
  modes, seed format, output columns and usage examples

* Tue Dec 22 2026 Jirka Hladky <hladky.jiri@gmail.com> - 0.96-2
- Drop the bogus Texinfo manual reference (SEE ALSO) that help2man
  appended to all three man pages; no such manual exists
* Mon Dec 21 2026 Jirka Hladky <hladky.jiri@gmail.com> - 0.96-1
- Update to PractRand 0.96 (released 2025-12-26)
- New RNGs: mrsf64/mrsf32, mrc64/mrc32/mrc16; rarns* and xsm* removed
- New core test BDayS2, new expanded battery tests LPerm16/LPerm16A
- New RNG expression syntax on the RNG_test command line, e.g.
  "xor(jsf32,AddToSeed(jsf32,1))"
- Gaussian output rewritten, now good to about 9 standard deviations
- Backported test-suite fixes from planet36/PractRand (Steve Ward):
  - NS3/DC7/LBGP could abort an expanded-battery run with
    "garbage p-value" (or crash under -te 20 -multithreaded)
  - FPF/64 misaligned its samples after the first batch, so folded
    results depended on the reporting checkpoints (upstream ticket #25)
  - -seed now also seeds the internal RNG when testing piped input,
    so such runs can be repeated exactly
  - NS3 p-value calibration fixes (double normalization of hw:core,
    gamma-fit p-values for skewed score sums, adjacent-sample
    covariance in hw:both)
- Build fix for the Test_calibration tool (upstream 0.96 ships
  "1 << 40" in an enum initializer, which g++ rejects)

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.951-15
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 0.951-14
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 0.951-13
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Sat Jan 18 2025 Fedora Release Engineering <releng@fedoraproject.org> - 0.951-12
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Wed Aug 07 2024 Miroslav Suchý <msuchy@redhat.com> - 0.951-11
- convert license to SPDX

* Fri Jul 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.951-10
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Fri Jan 26 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.951-9
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sun Jan 21 2024 Fedora Release Engineering <releng@fedoraproject.org> - 0.951-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Fri Jul 21 2023 Fedora Release Engineering <releng@fedoraproject.org> - 0.951-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Fri Jan 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 0.951-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Fri Jul 22 2022 Fedora Release Engineering <releng@fedoraproject.org> - 0.951-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Fri Jan 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 0.951-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Fri Jul 23 2021 Fedora Release Engineering <releng@fedoraproject.org> - 0.951-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Fri Apr 02 2021 Jirka Hladky <hladky.jiri@gmail.com> - 0.951-2
- Use recommended CXXFLAGS

* Tue Feb 23 2021 Jirka Hladky <hladky.jiri@gmail.com> - 0.951-1
- Improved documentation

* Sun Jan 19 2020 Jirka Hladky <hladky.jiri@gmail.com> - 0.95-1
- Initial package
