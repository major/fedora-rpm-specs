Name:     primesieve
Version:  13.0
Release:  1%{?dist}
Summary:  Fast prime number generator
License:  BSD-2-Clause
URL:      https://github.com/kimwalisch/primesieve
Source0:  https://github.com/kimwalisch/primesieve/archive/v%{version}.tar.gz
Requires: primesieve-libs%{?_isa} = %{version}-%{release}

BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  cmake >= 3.9
BuildRequires:  asciidoc

%description
primesieve is a program that generates primes using a highly optimized
sieve of Eratosthenes implementation. primesieve can generate primes
and prime k-tuplets up to 2^64.

%package -n primesieve-libs
Summary: C/C++ library for generating prime numbers

%description -n primesieve-libs
This package contains the shared runtime library for primesieve.

%package -n primesieve-devel
Summary: Development files for the primesieve library
Requires: primesieve-libs%{?_isa} = %{version}-%{release}

%description -n primesieve-devel
This package contains the C/C++ header files and the configuration
files for developing applications that use the primesieve library.
It also contains the API documentation of the library.

%prep
%setup -q -n %{name}-%{version}

%build
%cmake -DBUILD_STATIC_LIBS=OFF -DBUILD_TESTS=ON -DBUILD_MANPAGE=ON
%cmake_build

%install
%cmake_install

%ldconfig_scriptlets -n primesieve-libs

%check
%ctest

%files -n primesieve
%doc README.md ChangeLog
%{_bindir}/primesieve
%{_mandir}/man1/primesieve.1*

%files -n primesieve-libs
%license COPYING
%{_libdir}/libprimesieve.so.13*

%files -n primesieve-devel
%doc doc/C_API.md doc/CPP_API.md
%{_libdir}/libprimesieve.so
%{_includedir}/primesieve.h
%{_includedir}/primesieve.hpp
%dir %{_includedir}/primesieve
%{_includedir}/primesieve/StorePrimes.hpp
%{_includedir}/primesieve/iterator.h
%{_includedir}/primesieve/iterator.hpp
%{_includedir}/primesieve/primesieve_error.hpp
%dir %{_libdir}/cmake/primesieve
%{_libdir}/cmake/primesieve/*.cmake
%{_libdir}/pkgconfig/primesieve.pc

%changelog
* Sat Dec 05 2026 Kim Walisch <walki@fedoraproject.org> - 13.0-1
- build_clang_arm64.ps1: Update to LLVM/Clang 23.1.7, MSVC STL requires Clang >= 22
- Mod30Wheel.hpp, Erat.cpp: Start wheel turns at 7, shrinks overflow area by 14%
- ParallelSieve.cpp: Stop creating threads once the first thread has finished
- MemoryPool.cpp: Allocate 10, 10 and 12 buckets first to reduce memory usage
- EratBig.cpp, Wheel.hpp: Use consistent factor and add names for wheel entries
- Mod30Wheel.hpp: Cross off 7 multiples without branches in alignSievingPrime()
- CountPrintPrimes.cpp: Count prime k-tuplets using popcnt instead of lookup tables
- CountPrintPrimes.cpp: Print prime k-tuplets by processing 64 bits at once
- EratSmall.cpp: Store sieving primes in bucket lists to reduce memory allocations
- EratSmall.cpp: Cross off full wheel turns, align sieving primes to wheel turns
- EratMedium.cpp: Align sieving primes <= sieve size / 2 to wheel turns
- Erat.cpp: Merge the overflow area after the sieve array into the next segment
- config.hpp: Increase FACTOR_ERATSMALL from 0.2 to 1.0
- config.hpp: Reduce FACTOR_ERATMEDIUM from 3.0 to 1.5

* Sun Nov 15 2026 Kim Walisch <walki@fedoraproject.org> - 12.18-1
- multiarch_arm_sve.cmake: Disable ARM SVE runtime dispatching for GCC < 14 due to miscompilation
- RiemannR.cpp: Use max() instead of infinity() for -ffast-math compatibility
- actions.lock: Lock GitHub Actions to exact commits to prevent supply chain attacks

* Sat Nov 07 2026 Kim Walisch <walki@fedoraproject.org> - 12.17-2
- Fix rpminspect license check: Convert License LicenseRef-Callaway-BSD to SPDX BSD-2-Clause

* Sat Nov 07 2026 Kim Walisch <walki@fedoraproject.org> - 12.17-1
- PreSieve_arm_sve.hpp: Fix ambiguous svwhilelt_b8() call on macOS
- ci.yml: Compile Linux x64 tests with -march=x86-64, Ubuntu 26.04 enables AVX2
- primesieveConfig.cmake.in: Avoid overwriting the LOWER_COMPONENTS variable of consumers
- CMake: Prefix internal cache variables with PRIMESIEVE_ to avoid name collisions
- PreSieveTables.hpp: Simplify the lookup table generator program
- CMake: Require C++14 for the executable and tests
- Vector.hpp: Make Array member functions constexpr
- PreSieveTables.hpp: Fix MSVC initializing preSieveTables at startup
- scripts: Remove unused build_mingw64_x64.sh and build_mingw64_arm64.sh
- Add AGENTS.md file for AI agents
- ci.yml: Migrate Windows GCC CI from MINGW64 to UCRT64
- ci.yml: Check that SIMD runtime dispatch probes succeed
- CMake: Reuse cpu_arch_macros.hpp in SIMD runtime dispatch probes
- Implement SIMD runtime dispatching for MSVC compiler
- main.cpp: Add -march=native support to --cpu-info option
- popcnt.hpp: Add ARM NEON popcnt64() implementation for MSVC compiler
- popcnt.hpp: Get rid of popcnt64_native(), use _mm_popcnt_u64() instead
- cpu_arch_macros.hpp: New header to simplify SIMD preprocessor logic
- PrimeGenerator_arm_neon.hpp: Convert 1-bits from sieve array to primes using ARM NEON
- PrimeGenerator_x86_avx512.hpp: New AVX512 algorithm with fewer branch mispredictions
- PrimeGenerator_x86_avx2.hpp: Convert 1-bits from sieve array to primes using AVX2
- PrimeGenerator.hpp: Update SIMD runtime dispatching
- PreSieve.cpp: Update SIMD runtime dispatching
- PreSieve.cpp: Use ARM NEON only on 64-bit ARM CPUs
- PreSieve.cpp: Enable SSE2 algorithm for MSVC on x64
- PreSieve_x86_avx2.hpp: Add AVX2 pre-sieving algorithm
- CMakeLists.txt: Building now requires C++14 (linking still works using C++11)
- macros.hpp: Add NO_UNROLL_LOOP and NO_VECTORIZE_LOOP macros
- CpuInfo.cpp: Fix uninitialized read of 32-bit hw.logicalcpu sysctl on macOS

* Mon Sep 28 2026 Kim Walisch <walki@fedoraproject.org> - 12.16-1
- Fix MinGW GCC 16 assertion warning in debug mode
- Remove unnecessary integer literal suffixes
- primesieve.pc.in: Add missing libatomic dependency
- ci.yml: Add pkg-config and CMake find_package() CI tests
- iterator.h: Fix -Wundef warnings
- C_API.md: Add primesieve_iterator section
- CPP_API.md: Add primesieve::iterator section

* Thu Jul 16 2026 Kim Walisch <walki@fedoraproject.org> - 12.15-1
- Fix LLVM/Clang -Wunused-template warning
- CpuInfo.cpp: Use primesieve::Vector instead of std::vector
- nthPrime.cpp: Fix undefined behavior
- util.hpp: Fix undefined behavior in littleendian_cast<T>()
- PrimeGenerator_x86_avx512.hpp: Fix undefined behavior
- CountPrintPrimes.cpp: Fix undefined behavior
- popcount.hpp: Fix undefined behavior
- PreSieve_arm_sve.hpp: Improve ARM SVE multiarch runtime dispatch
- multiarch_sve_arm.cmake: Update the ARM SVE compiler support check to match
- CMakeLists.txt: Fix Emscripten (WebAssembly) compiliation failure

* Fri May 08 2026 Kim Walisch <walki@fedoraproject.org> - 12.14-2
- ParallelSieve.cpp: Fix CPU false sharing
- PrimeSieveClass.hpp: Fix CPU false sharing

* Thu May 07 2026 Kim Walisch <walki@fedoraproject.org> - 12.14-1
- malloc_vector.h: Fix undefined behavior
- calculator.hpp: Fix std::tolower undefined behavior
- CpuInfo.cpp: Fix std::isdigit undefined behavior
- CmdOptions.cpp: Fix 64-bit integer overflow in optionTimeout()
- PrimeSieveClass.cpp: Reduce mutex contention
- iterator-c.cpp: Fix use after free in primesieve_free_iterator()
- config.hpp: Add MAX_CACHE_LINE_SIZE
- macros.hpp: Add MAYBE_UNUSED
- Vector.hpp: Improve Vector exception safety
- GitHub Actions CI: Fix node 20 deprecation warning
- CMakeLists.txt: On Windows rename static library to primesieve_static.lib #183
- CMakeLists.txt: Remove WITH_MSVC_CRT_STATIC option

* Fri Feb 06 2026 Kim Walisch <walki@fedoraproject.org> - 12.13-1
- Fix missing version in .pc file

* Mon Jan 26 2026 Kim Walisch <walki@fedoraproject.org> - 12.12-1
- CMakeLists.txt: Fix CMAKE_PROJECT_VERSION not defined
- doc/Doxyfile.in: REVERSE workaround for Doxygen/LaTeX broken tables
- Automated building Windows binaries using GitHub Actions CI
- build_clang_x64.ps1: New Clang Windows x64 build script
- build_clang_arm64.ps1: New Clang Windows ARM64 build script

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 12.11-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Sun Dec 14 2025 Kim Walisch <walki@fedoraproject.org> - 12.11-1
- calculator.hpp: Update to version 2.0 with improved error handling
- test/calculator.cpp: Add much more tests for calculator.hpp
- PreSieve.cpp: Simplify SIMD runtime dispatching
- CountPrintPrimes.cpp: Faster printing of primes to stdout
- CmdOptions.cpp: Prevent multiple different --print options
- CMakeLists.txt: Set CMAKE_VISIBILITY_INLINES_HIDDEN=ON by default
- BUILD.md: Update MSVC build instructions

* Tue Nov 04 2025 Kim Walisch <walki@fedoraproject.org> - 12.10-1
- Fix undefined behavior in Bucket allocation
- Enable ARM SVE for Mingw-w64 on ARM64
- Improve Windows libprimesieve.dll support
- BUILD.md: Add WebAssembly/Emscripten build instructions

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 12.9-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Sat May 17 2025 Kim Walisch <walki@fedoraproject.org> - 12.9-1
- CMakeLists.txt: Speed up build by removing compile dependencies
- Move private header files from /include to /src
- src/CMakeLists.txt: Update for private header files in /src
- test/CMakeLists.txt: Update for private header files in /src
- Vector.hpp: Get rid of std::is_trivial which is deprecated in C++26

* Sun Apr 13 2025 Kim Walisch <walki@fedoraproject.org> - 12.8-4
- Fix changelog issue in primesieve.spec

* Sun Apr 13 2025 Kim Walisch <walki@fedoraproject.org> - 12.8-3
- Improve littleendian_cast.hpp for big-endian CPUs

* Sun Apr 13 2025 Kim Walisch <walki@fedoraproject.org> - 12.8-2
- Revert littleendian_cast.hpp to fix s390x test failures

* Sun Apr 13 2025 Kim Walisch <walki@fedoraproject.org> - 12.8-1
- Vectorize primesieve::iterator.prev_prime() using AVX512
- api.cpp: Tune sieve array size
- PreSieve.cpp: Simplify SIMD code
- PreSieve_default.hpp: New algorithm that is also fast using -Os and -O2
- PreSieve_arm_neon.hpp: New file, contains ARM NEON algorithm
- PreSieve_arm_sve.hpp: New file, contains ARM SVE algorithm
- PreSieve_x86_avx512.hpp: New file, contains AVX512 algorithm
- PreSieve_x86_sse2.hpp: New file, contains SSE2 algorithm
- ci/benchmark.yaml: Add CI test to detect performance regressions
- README.md: Fix Markdown math formula
- README.md: Add stress testing section
- C_API.md: Fix Markdown math formula
- CPP_API.md: Fix Markdown math formula

* Sun Mar 02 2025 Kim Walisch <walki@fedoraproject.org> - 12.7-1
- multiarch_sve_arm.cmake: Improve ARM SVE detection
- src/arch/arm/sve.cpp: Detect ARM SVE on Linux and Windows
- EratBig.cpp: Simplify bucket handling
- Erat.cpp: Tune sieve size using FACTOR_SIEVESIZE

* Sat Jan 18 2025 Fedora Release Engineering <releng@fedoraproject.org> - 12.6-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Mon Nov 18 2024 Kim Walisch <walki@fedoraproject.org> - 12.6-2
- Improved CPU cache detection

* Sun Nov 17 2024 Kim Walisch <walki@fedoraproject.org> - 12.6-1
- Added AVX512 and ARM SVE pre-sieving.

* Sat Oct 26 2024 Kim Walisch <walki@fedoraproject.org> - 12.5-1
- Improve thread load balancing for large number of CPU cores.

* Wed Sep 04 2024 Miroslav Suchý <msuchy@redhat.com> - 12.4-2
- convert license to SPDX

* Wed Jul 31 2024 Kim Walisch <walki@fedoraproject.org> - 12.4-1
- Improve CPUID code on x86 CPUs.
- Improve popcnt functions.

* Fri Jul 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 12.3-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Wed Apr 17 2024 Kim Walisch <walki@fedoraproject.org> - 12.3-2
- Fix incorrect AXV512 example in C_API.md
- Fix incorrect AXV512 example in CPP_API.md

* Tue Apr 16 2024 Kim Walisch <walki@fedoraproject.org> - 12.3-1
- Add runtime POPCNT detection using CPUID for x86 CPUs
- Improve GCC/Clang multiarch preprocessor logic
- CMakeLists.txt: Remove POPCNT/BMI check for x86 CPUs

* Sun Mar 10 2024 Kim Walisch <walki@fedoraproject.org> - 12.1-1
- CMakeLists.txt: Fix undefined reference to pthread_create
- Fix -ffast-math failure of --test option
- Fix musl libc issue in unit tests
- Improve status output

* Mon Feb 19 2024 Kim Walisch <walki@fedoraproject.org> - 12.0-2
- Increase .so version to 12

* Mon Feb 19 2024 Kim Walisch <walki@fedoraproject.org> - 12.0-1
- New --stress-test[=MODE] command-line option
- Faster Riemann R function implementation
- New -R && --RiemannR command line options
- New --RiemannR-inverse command line option
- Add new --timeout option for stress testing
- Improve command-line option handling

* Fri Jan 26 2024 Fedora Release Engineering <releng@fedoraproject.org> - 11.2-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sun Jan 21 2024 Fedora Release Engineering <releng@fedoraproject.org> - 11.2-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Wed Jan 10 2024 Kim Walisch <walki@fedoraproject.org> - 11.2-3
- New build required after fixing date in 11.2-2 changelog

* Wed Jan 10 2024 Kim Walisch <walki@fedoraproject.org> - 11.2-2
- Update to latest primesieve release archive from GitHub

* Tue Jan 09 2024 Kim Walisch <walki@fedoraproject.org> - 11.2-1
- Fix CMake libatomic detection
- Improved nth prime algorithm
- Fix off by 1 error in OpenMP example in C_API.md
- Fix off by 1 error in OpenMP example in CPP_API.md

* Fri Jul 21 2023 Fedora Release Engineering <releng@fedoraproject.org> - 11.1-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Sat May 13 2023 Kim Walisch <walki@fedoraproject.org> - 11.1-3
- Update to latest primesieve release archive from GitHub
- Fix incorrect date of version 11.1-1 in changelog

* Sat May 13 2023 Kim Walisch <walki@fedoraproject.org> - 11.1-2
- Fix incorrect date in changelog

* Sat May 13 2023 Kim Walisch <walki@fedoraproject.org> - 11.1-1
- Update to primesieve-11.1
- Vectorized pre-sieving algorithm using x64 SSE2 and ARM NEON
- Added POPCNT algorithm for x64 & AArch64
- Fix -Wstrict-prototypes warnings

* Fri Jan 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 11.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Wed Dec 07 2022 Kim Walisch <walki@fedoraproject.org> - 11.0-1
- Update to primesieve-11.0
- primesieve version now match libprimesieve version (.so version)
- Added new primesieve::iterator::jump_to() method (C++ API)
- Added new primesieve_jump_to() function (C API)
- Mark primesieve_skipto() as deprecated
- Fix use after free in primesieve::iterator::clear()
- Fix use after free in primesieve_iterator_clear()
- Fix potential memory leak in malloc_vector.hpp

* Fri Jul 22 2022 Fedora Release Engineering <releng@fedoraproject.org> - 8.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Fri Jul 08 2022 Kim Walisch <walki@fedoraproject.org> - 8.0-2
- Make SONAME explicit
- Fix changelog entry
- Increase version to 8.0-2 for new build

* Thu Jul 07 2022 Kim Walisch <walki@fedoraproject.org> - 8.0-1
- Update to primesieve-8.0
- Added multiarch support (POPCNT, BMI2, AVX512) for x64 CPUs
- Generating an array (or vector) of primes is up to 20% faster
- Main CMakeLists.txt has been split up into multiple modules
- Improved documentation of C & C++ APIs

* Tue May 03 2022 Kim Walisch <walki@fedoraproject.org> - 7.9-2
- Update to latest Fedora spec CMake syntax
- Update documentation files of primesieve-devel

* Tue May 03 2022 Kim Walisch <walki@fedoraproject.org> - 7.9-1
- Update to primesieve-7.9
- Reduced memory usage and faster initialization
- Reduced branch mispredictions by up to 30%
- Improved nth prime approximation
- Increase max sieve array size to 8 KiB

* Sun Jan 30 2022 Kim Walisch <walki@fedoraproject.org> - 7.8-1
- Update to primesieve-7.8
- Improved pre-sieving, up to 10% speedup
- Improved primesieve::iterator, up to 15% speedup

* Fri Jan 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 7.7-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Wed Dec 08 2021 Kim Walisch <walki@fedoraproject.org> - 7.7-1
- Update to primesieve-7.7
- Improved cache size detection on big.LITTLE CPUs

* Fri Jul 23 2021 Fedora Release Engineering <releng@fedoraproject.org> - 7.6-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Tue Mar 30 2021 Jonathan Wakely <jwakely@redhat.com> - 7.6-4
- Rebuilt for removed libstdc++ symbol (#1937698)

* Wed Jan 27 2021 Fedora Release Engineering <releng@fedoraproject.org> - 7.6-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Sat Jan 09 2021 Kim Walisch <walki@fedoraproject.org> - 7.6-2
- Fix version number in ChangeLog

* Sat Jan 09 2021 Kim Walisch <walki@fedoraproject.org> - 7.6-1
- Update to primesieve-7.6

* Tue Aug 04 2020 Kim Walisch <walki@fedoraproject.org> - 7.5-6
- Fix CMake doc target issue, indicate path

* Tue Aug 04 2020 Kim Walisch <walki@fedoraproject.org> - 7.5-5
- Fix CMake issue, CMake build directory changed in Fedora 33

* Sat Aug 01 2020 Fedora Release Engineering <releng@fedoraproject.org> - 7.5-4
- Second attempt - Rebuilt for
  https://fedoraproject.org/wiki/Fedora_33_Mass_Rebuild

* Tue Jul 28 2020 Fedora Release Engineering <releng@fedoraproject.org> - 7.5-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_33_Mass_Rebuild

* Thu Jan 30 2020 Fedora Release Engineering <releng@fedoraproject.org> - 7.5-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_32_Mass_Rebuild

* Mon Jan 06 2020 Kim Walisch <walki@fedoraproject.org> - 7.5-1
- Update to primesieve-7.5

* Fri Jul 26 2019 Fedora Release Engineering <releng@fedoraproject.org> - 7.4-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_31_Mass_Rebuild

* Tue Apr 23 2019 Kim Walisch <walki@fedoraproject.org> - 7.4-2
- Rename libprimesieve to primesieve-libs
- Rename libprimesieve-devel to primesieve-devel
- Increase CMake version to >= 3.7

* Mon Apr 08 2019 Kim Walisch <walki@fedoraproject.org> - 7.4-1
- Update to primesieve-7.4
- Move Requires before description
- Drop libprimesieve-static package

* Sun Jul 08 2018 Kim Walisch <walki@fedoraproject.org> - 7.0-1
- Update to primesieve-7.0
- Fix erroneous date in changelog

* Sat Mar 24 2018 Kim Walisch <walki@fedoraproject.org> - 6.4-5
- Update to primesieve-6.4

* Fri Feb 16 2018 Kim Walisch <walki@fedoraproject.org> - 6.4-4
- Add libprimesieve package
- Improve summaries and descriptions
- Update to primesieve-6.4-rc2

* Tue Feb 06 2018 Kim Walisch <walki@fedoraproject.org> - 6.4-3
- Fix new issues from package review

* Wed Jan 31 2018 Kim Walisch <walki@fedoraproject.org> - 6.4-2
- Fix issues from package review

* Tue Jan 30 2018 Kim Walisch <walki@fedoraproject.org> - 6.4-1
- Initial package
