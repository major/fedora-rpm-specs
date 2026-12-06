Name:           primecount
Version:        9.1
Release:        2%{?dist}
Summary:        Fast prime counting function implementation
License:        BSD-2-Clause
URL:            https://github.com/kimwalisch/%{name}/
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

# See https://fedoraproject.org/wiki/Changes/EncourageI686LeafRemoval
ExcludeArch:    %{ix86}

BuildRequires:  asciidoc
BuildRequires:  cmake
BuildRequires:  gcc-c++
%ifarch %{x86_64} ia64 %{power64}
BuildRequires:  libquadmath-devel
%endif
BuildRequires:  make
BuildRequires:  primesieve-devel

Requires:       %{name}-libs%{?_isa} = %{version}-%{release}

%description
Primecount is a command-line program and C++ library that counts the
primes below an integer x<=10**31 using highly optimized implementations
of the combinatorial prime counting algorithms.

Primecount includes implementations of all important combinatorial prime
counting algorithms known up to this date all of which have been
parallelized using OpenMP.  Primecount contains the first ever open
source implementations of the Deleglise-Rivat algorithm and Xavier
Gourdon's algorithm (that works).  Primecount also features a novel load
balancer that is shared amongst all implementations and that scales up
to hundreds of CPU cores.  Primecount has already been used to compute
several world records e.g. pi(10**27)
(http://www.mersenneforum.org/showthread.php?t=20473) and
nth_prime(10**24) (https://oeis.org/A006988).

%package        libs
Summary:        C++ library for fast prime counting

%description    libs
This package contains a C++ library for counting primes below an
integer.  See the primecount package for a command line interface.

%package        devel
Summary:        Headers and library links for libprimecount
Requires:       %{name}-libs%{?_isa} = %{version}-%{release}

%description    devel
This package contains files necessary to develop applications that use
libprimecount.

%prep
%autosetup -p1

%build
# WITH_FLOAT128 should be ON only for architectures:
# - with a __float128 type that is different from long double
# - with libquadmath
# As of GCC 12:
# - All x86/x86_64 CPUs have __float128; it is different from long double
# - ppc64le has __float128; it is the same as long double
# - No other architecture has libquadmath
%cmake -DBUILD_LIBPRIMESIEVE=OFF \
       -DBUILD_MANPAGE=ON \
       -DBUILD_SHARED_LIBS=ON \
       -DBUILD_STATIC_LIBS=OFF \
%ifarch %{x86_64}
       -DWITH_FLOAT128=ON \
%endif
       -DBUILD_TESTS=ON
%cmake_build

%install
%cmake_install

%check
%ctest

%files
%doc README.md
%{_bindir}/primecount
%{_mandir}/man1/primecount.1*

%files          libs
%license COPYING
%{_libdir}/libprimecount.so.9*

%files          devel
%doc ChangeLog doc/*.pdf doc/*.md
%{_includedir}/primecount.h
%{_includedir}/primecount.hpp
%{_libdir}/libprimecount.so
%dir %{_libdir}/cmake/primecount
%{_libdir}/cmake/primecount/*.cmake
%{_libdir}/pkgconfig/primecount.pc

%changelog
* Sat Dec 05 2026 Kim Walisch <walki@fedoraproject.org> - 9.1-2
- Rebuild for new primesieve-13.0 library

* Thu Nov 26 2026 Kim Walisch <walki@fedoraproject.org> - 9.1-1
- Fix incorrect changelog formatting

* Thu Nov 26 2026 Kim Walisch <walki@fedoraproject.org> - 9.1-0
- ThreadPool.cpp: New thread pool designed for primecount, replaces OpenMP
- ThreadPool.cpp: Prevent unloading libprimecount (e.g. dlclose(), FreeLibrary()) once the thread pool is used
- pin_library.cmake: Check for dladdr() and dlopen() with RTLD_NODELETE
- CMake: Remove WITH_OPENMP option, primecount is always multi-threaded
- D.cpp: Tune threads, up to 1.5x faster, much faster for non-default alpha
- AC_*.hpp: Extract AC workers with per-thread state and enable ARM SVE helper inlining
- phi.cpp: Tune threads for Legendre and Meissel, up to 2.5x faster pi_legendre(x)
- Phi0.cpp: Limit threads to sqrt(y) / 160, up to 2x faster Phi0(x, y)
- S2_hard.cpp: Tune threads, up to 3.5x faster pi_deleglise_rivat(x) for large alpha
- S2_easy.cpp: Limit threads to x^(1/3) / 500, up to 1.3x faster S2_easy(x, y)
- P3.cpp: Increase number of threads, up to 1.5x faster P3(x, a)
- FactorTable.hpp: Use sqrt(y) / 100 threads, up to 1.25x faster pi(x) for x ~ 1e15
- FactorTable.hpp: Reuse the primes and PiTable of the caller, up to 2.5x faster initialization
- FactorTable.hpp: Initialize the factor table in L2 cache sized segments, up to 2.5x faster
- PiTable.cpp: Use sqrt(x) / 300 threads in get_primes(), up to 1.05x faster pi(x)
- PiTable.cpp: Use sqrt(x) / 400 threads to initialize the PiTable, up to 1.03x faster pi(x)
- AC_fastdivider.hpp: Use sqrt(primes) / 60 threads to initialize FastDivider, up to 1.05x faster pi(x)
- doc/StatusS2-tuning.md: Remove OpenMP from the logging patch
- nth_prime_sieve.cpp: Use nested parallel jobs instead of OpenMP tasks
- nth_prime_sieve.cpp: Round up threads per segment, up to 1.2x faster sieving
- Update to primesieve-12.18 library which fixes GCC < 14 crashes on ARM64 CPUs without ARM SVE
- actions.lock: Lock GitHub Actions to exact commits to prevent supply chain attacks
- test/StatusS2.cpp: Fix broken test on i586 OpenSUSE
- LogarithmicIntegral.cpp: Use max() instead of infinity() for -ffast-math compatibility
- RiemannR.cpp: Use max() instead of infinity() for -ffast-math compatibility
- int128_t.hpp: Remove pstd::numeric_limits<T>::infinity()
- util.cpp: Fix ambiguous log() and sqrt() calls with int128_t in strict C++14 builds
- Windows build scripts: Use primecount-9.0 archives for README.txt

* Sat Nov 07 2026 Kim Walisch <walki@fedoraproject.org> - 9.0-1
- main.cpp: Avoid KMP_BLOCKTIME warnings with LLVM OpenMP before version 18
- StatusS2.cpp: Tune the work model of D, S2_hard and LMO separately
- LoadBalancerS2.cpp: Limit segment size growth to avoid huge workloads
- LoadBalancerS2.cpp: Increase per-thread segment size, improves scaling
- LoadBalancerS2.cpp: Remove lazy initialization of workload finish times
- D.cpp: Limit threads to sqrt(x / y) / 150, up to 1.3x faster for x < 1e16
- pi_lmo_parallel.cpp: Limit threads to sqrt(x / y) / 300, up to 2x faster
- S2_hard.cpp: Limit threads to sqrt(x / y) / 250, up to 1.7x faster
- AC_*.hpp: Limit threads to x^(1/6) / 4, up to 1.5x faster for x < 1e17
- LoadBalancerP2.cpp: Tune threads and chunk sizes, up to 2x faster B and P2
- Choose default status precision using estimated runtime and thread count
- LoadBalancerP2, LoadBalancerAC: Throttle status printing in C++14 builds
- StatusS2.cpp: Smoother status for D, S2_hard and LMO using a model of
  the special leaves' work distribution
- FastDivider.hpp: New faster multiply-shift division by precomputed
  reciprocals, replaces libdivide in AC and S2_easy
- CMake: Rename WITH_LIBDIVIDE option to WITH_FASTDIVIDER
- CMake: Disable FastDivider if not supported by the compiler (32-bit)
- Remove libdivide.h, rename AC_libdivide.hpp to AC_fastdivider.hpp
- Gourdon: Compute part of D and the former C1 easy leaves using a weighted
  Dirichlet hyperbola algorithm, cancelling prime-leaf sieve queries
- AC_*.hpp: New C1_hyperbola formula computes the hyperbola terms at
  positions < p^2 using the segmented pi(x) lookup table
- D: Bound the outer prime loops by x^(1/4) and skip factor-table scans
  when the remaining cofactors must be prime
- Gourdon: Share one PiTable between Sigma, Phi0, AC and D, and extract
  Phi0's primes from it instead of sieving them again
- AC.cpp: Reduce memory usage by limiting the primes vector to the range
  required by the A, C1 and C2 formulas
- Gourdon: Remove the z parameter and --alpha-y/--alpha-z options;
  use --alpha to tune y
- Gourdon: Allow y = sqrt(x) and simplify algorithm bounds
- Apply --alpha only to the requested computation, without affecting
  nested pi(x) calls
- test.cpp: Support --alpha with --test and parse all options before testing
- FactorTable.hpp: Reduce Deleglise-Rivat S2_hard memory using 16-bit
  prime factor ordinals; share the implementation with Gourdon D
- D, S2_hard, LMO: Reduce integer divisions in the cofactor bounds
- D_avx2.hpp: Add AVX2 filtering and runtime dispatch for Gourdon D
- D_arm_sve.hpp: Fix ambiguous svwhilelt_b64() call on macOS
- PhiTiny.cpp: Use static lookup tables instead of initializing them at startup
- CMake: Avoid internal variable name collisions with parent projects
- CMake: Fix C++14 compiler mode for the executable and tests, including
  Emscripten builds
- Build Windows x64 binaries and run Windows GCC CI using UCRT64
- Add SIMD runtime dispatching support for the MSVC compiler
- popcnt.hpp: Use ARM NEON population count with the MSVC ARM64 compiler
- Remove libdivide BuildRequires, unbundling and CFLAGS, no longer used
- Update License to BSD-2-Clause, libdivide.h is no longer included

* Mon Sep 28 2026 Kim Walisch <walki@fedoraproject.org> - 8.8-1
- D_arm_neon.hpp: ARM NEON filtering for Gourdon's D algorithm
- D.cpp: Refactor runtime SIMD dispatching
- AC.cpp: Refactor runtime SIMD dispatching
- Fix potential MinGW GCC 16 assertion warning in debug mode
- AC_libdivide.hpp: Factor out inner-loop arithmetic using sum_pi_libdivide()
- AC_default.hpp: Factor out inner-loop arithmetic using sum_pi()
- Remove unnecessary integer literal suffixes
- sieve/count_simd.hpp: New ARM NEON sieve count kernel, for ARM CPUs without ARM SVE
- D_arm_sve.hpp: Use manual ARM SVE vectorization instead of relying on auto-vectorization
- D_arm_sve.hpp: Improve CPU pipelining
- D_avx512.hpp: Improve CPU pipelining
- D_default.hpp: Improve CPU pipelining
- AC_arm_sve.hpp: Add ARM SVE implementation of AC algorithm
- AC.cpp: Add ARM SVE runtime dispatch
- fast_div.hpp: Add ARM SVE integer division functions
- test/fast_div.cpp: Add ARM SVE tests
- Add AGENTS.md file for AI agents
- Update to libprimesieve 12.16

* Sun Aug 16 2026 Kim Walisch <walki@fedoraproject.org> - 8.7-0
- primecount now requires C++14 or later (only for building, linking still works with C++11)
- nth_prime_sieve.cpp: Fix rare OpenMP multi-threading bug
- Fix GCC/Clang -Wundef warnings
- PiTable.cpp: Add multi-threaded primes vector initialization
- FactorTableD.hpp: Reduce Gourdon D memory using 16-bit prime factor ordinals
- primecount.pc.in: Add missing libatomic and libquadmath dependencies
- primecountConfig.cmake.in: Only find OpenMP when required
- ci.yml: Add pkg-config and CMake find_package() CI tests
- D_arm_sve.hpp: Fix GCC ARM SVE failed auto-vectorization
- Fix get_max_x() for x > 10^31
- CmdOptions.cpp: Detect too many input numbers
- P2.cpp: Fix potential 64-bit integer overflow
- phi.cpp: Fix phi(x, a) for x >= 4611686065672028281 which requires primes > INT32_MAX
- lmo/*.cpp: Fix int32_t primes overflow
- api.cpp: Fix nth_prime() error message
- api.cpp: Fix 128-bit nth_prime() for negative inputs
- main.cpp: Validate 128-bit to 64-bit integer conversions
- LoadBalancerS2.cpp: Fix Clang scaling issue
- AC.cpp: Improve clustered easy leaves algorithm using Gourdon's inversion equality
- AC.cpp: Implement segmented C1 algorithm to improve cache efficiency
- AC.cpp: Use multi-threading to initialize the libdivide vector
- util.cpp: Retune Gourdon alpha factors due to improved C algorithm
- test.cpp: Improve test coverage using alternate alpha_z values
- doc/Easy-Special-Leaves.pdf: Add description of new C algorithm
- doc/alpha-factor-gourdon.pdf: Retune Gourdon alpha factors

* Thu Jul 16 2026 Kim Walisch <walki@fedoraproject.org> - 8.6-1
- count_simd.hpp: Prevent loop unrolling to reduce branch mispredictions
- Sieve.cpp: New sieving algorithm for small primes
- Sieve_count_simd.hpp: Fix undefined behavior
- Sieve.hpp: Use Vector<uint64_t> sieve to fix undefined behavior
- Move the sieve source files into the new src/sieve directory
- Fix LLVM/Clang -Wunused-template warning
- Improve ARM SVE runtime dispatch
- multiarch_arm_sve.cmake: Update the ARM SVE compiler support check to match

* Tue May 19 2026 Jerry James  <loganjerry@gmail.com> - 8.5-4
- Stop building for 32-bit x86
- Remove obsolete ldconfig_scriptlets macro
- Use macros for architecture families
- Enable future use of AVX2/AVX512 with libdivide

* Sun May 10 2026 Kim Walisch <walki@fedoraproject.org> - 8.5-3
- OpenMP.cmake: Fix LLVM OpenMP detection

* Sun May 10 2026 Kim Walisch <walki@fedoraproject.org> - 8.5-2
- main.cpp: Fix MSVC getenv deprecation warning
- ci.yml: Add Windows/Clang GitHub Actions CI tests

* Sun May 10 2026 Kim Walisch <walki@fedoraproject.org> - 8.5-1
- ci.yml: Add FreeBSD GitHub Actions CI tests
- PiTable.cpp: Annotate OpenMP barrier with nowait
- main.cpp: Set LLVM OpenMP environment variables to tune performance
- CMakeLists.txt: Set WITH_DIV32=OFF by default to fix Clang-22 performance regression in the D algorithm
- CMakeLists.txt: Add support for building primecount as a shared library (primecount.dll) on Windows using MSVC
- CMakeLists.txt: Remove WITH_MSVC_CRT_STATIC option
- FactorTable.hpp: Fix 64-bit integer overflow
- CmdOptions.cpp: Validate alpha tuning factor command-line options
- calculator.hpp: Fix std::tolower() undefined behavior
- util.cpp: Improve get_time() precision
- StatusS2.cpp: Support use in lockfree code
- LoadBalancerS2.cpp: Use lockfree implementation, get rid of mutex
- LoadBalancerAC.cpp: Use lockfree implementation, get rid of mutex
- LoadBalancerP2.cpp: Use lockfree implementation, get rid of mutex
- nth_prime.cpp: Use new nth_prime_sieve() implementation
- nth_prime_sieve.cpp: Improved multi-threading
- RiemannR.cpp: Add RiemannR(psi(x)) implementation
- CmdOptions.cpp: Add --RiemannR-psi & --RiemannR-psi-inverse
- README.md: Document --RiemannR-psi & --RiemannR-psi-inverse
- doc/primecount.txt: Add --RiemannR-psi & --RiemannR-psi-inverse
- doc/primecount.1: Add --RiemannR-psi & --RiemannR-psi-inverse
- test/nth_prime_sieve.cpp: Update nth_prime_sieve() test
- test/RiemannR_psi.cpp: New test for RiemannR(psi(x)) implementation

* Sun Apr 05 2026 Kim Walisch <walki@fedoraproject.org> - 8.4-1
- test/codegen: Add assembly code generation tests
- doc/Hard-Special-Leaves-SIMD-Filtering.pdf: New math paper about the branchfree SIMD hard special leaves algorithm
- Vector.hpp: Improve Vector exception safety
- Sieve_count_simd.hpp: Tune AVX512 and ARM SVE kernels
- D_avx512.hpp: Implement new branchfree AVX512 algorithm
- D_arm_sve.hpp: Implement new branchfree ARM SVE algorithm
- D.cpp: Implement new branchfree portable D algorithm
- FactorTableD.hpp: Add direct data() access and improve 32-bit/64-bit support for the new D algorithms
- popcnt.hpp: Add popcnt64_native() to bypass POPCNT runtime checks
- multiarch_avx512_vpopcnt.cmake: Require AVX512BW and AVX512VL
- cpu_arch_macros.hpp: Require AVX512BW and AVX512VL
- cpu_supports_avx512_vpopcnt.hpp: Detect AVX512BW and AVX512VL
- cpuid.cpp: Detect AVX512BW and AVX512VL
- multiarch_arm_sve.cmake: Improve ARM SVE compile test for svcompact()
- sve.cpp: Clarify ARM SVE detection requirements
- Sieve.hpp: Update AVX512 attributes to use AVX512BW and AVX512VL
- Sieve_count_start_stop.hpp: Remove count_algo_name() and update AVX512 attributes
- Sieve_count_stop.hpp: Simplify count() algorithm selection
- S2_hard.cpp: Remove obsolete SIMD-specialized thread code
- pi_lmo_parallel.cpp: Remove obsolete SIMD-specialized thread code
- pi_lmo5.cpp: Remove bit counting algorithm status output

* Tue Mar 17 2026 Kim Walisch <walki@fedoraproject.org> - 8.3-2
- Fix invalid changelog formatting in 8.3-1

* Tue Mar 17 2026 Kim Walisch <walki@fedoraproject.org> - 8.3-1
- fast_div.hpp: Improve x64 assembly
- S2_easy.cpp: Bidirectional clustered easy leaves optimization
- AC.cpp: Bidirectional clustered easy leaves optimization
- AC.cpp: Cast to smaller type optimization
- SegmentedPiTable.hpp: Use faster lightweight compression
- SegmentedPiTable.cpp: Use faster lightweight compression
- SegmentedPiTable.cpp: Do not interleave pi and bits lookup tables
- SegmentedPiTable.cpp: Reuse primesieve::iterator object when initializing multiple segments
- LoadBalancerAC.cpp: Tune single thread performance
- Sieve.cpp: Optimize cross_off() and cross_off_count()
- Sieve.cpp: Tune minimum counter distance
- nth_prime_sieve.hpp: Optimize 128-bit division on x64 CPUs
- util.hpp: Tune alpha_z for new AC algorithm
- README.md: Update benchmark timings

* Fri Feb 06 2026 Kim Walisch <walki@fedoraproject.org> - 8.2-1
- Fix missing version in .pc file

* Mon Jan 26 2026 Kim Walisch <walki@fedoraproject.org> - 8.1-9
- S2_easy.cpp: Fix "#pragma omp master" deprecated in OpenMP 5.1
- Fix incorrect release number in previous changelog entry

* Mon Jan 26 2026 Kim Walisch <walki@fedoraproject.org> - 8.1-0
- CMakeLists.txt: Fix CMAKE_PROJECT_VERSION not defined
- AC.cpp: Up to 15% faster due to improved instruction level parallelism
- Sieve_count*.hpp: Improve GCC conditional move code gen
- Automated building Windows binaries using GitHub Actions CI

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 8.0-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Wed Dec 17 2025 Kim Walisch <walki@fedoraproject.org> - 8.0-7
- Yet another rebuild due to automated test network timeout

* Wed Dec 17 2025 Kim Walisch <walki@fedoraproject.org> - 8.0-6
- Rebuild due to Fedora Automated tests timeout

* Tue Dec 16 2025 Kim Walisch <walki@fedoraproject.org> - 8.0-5
- Use ANSI escape sequence to clear terminal text line

* Mon Dec 15 2025 Kim Walisch <walki@fedoraproject.org> - 8.0-4
- Fix status output in --AC option

* Mon Dec 15 2025 Kim Walisch <walki@fedoraproject.org> - 8.0-3
- Rebuild due to bodhi automated test failure (Fedora network down)

* Sun Dec 14 2025 Kim Walisch <walki@fedoraproject.org> - 8.0-2
- Fix flickering when using --status option

* Sun Dec 14 2025 Kim Walisch <walki@fedoraproject.org> - 8.0-1
- api.cpp: Fix broken 128-bit nth prime function
- util.cpp: Fix undefined behavior in to_string()
- calculator.hpp: Add code to detect integer overflows
- LoadBalancerP2.cpp: Faster critical section
- LoadBalancerS2.cpp: Faster critical section
- LoadBalancerAC.cpp: Faster critical section
- nth_prime.cpp: Improve status output
- AC.cpp: Improved instruction level parallelism
- AC_libdivide.cpp: Improved instruction level parallelism
- D.cpp: Refactor runtime dispatch to optimized SIMD algorithm
- S2_hard.cpp: Refactor runtime dispatch to optimized SIMD algorithm
- pi_lmo_parallel.cpp: Add support for runtime dispatch to optimized SIMD algorithm
- Move S2_easy_libdivide.cpp code into S2_easy.cpp
- Move AC_libdivide.cpp code into AC.cpp
- src/app/test.cpp: Speed up tests
- CMakeLists.txt: Set CMAKE_VISIBILITY_INLINES_HIDDEN = ON by default

* Tue Nov 04 2025 Kim Walisch <walki@fedoraproject.org> - 7.20-1
- pi_gourdon.cpp: Quickly verify pi(x) results
- pi_deleglise_rivat.cpp: Quickly verify pi(x) results
- pi_lmo_parallel.cpp: Quickly verify pi(x) results
- CmdOptions.cpp: Add --double-check option
- build_mingw64_arm64.sh: Enable ARM SVE for Mingw-w64 on ARM64
- doc/Easy-Special-Leaves.pdf: Converted Markdown to LaTeX
- doc/Hard-Special-Leaves.pdf: Converted Markdown to LaTeX
- doc/Partial-Sieve-Function.pdf: Converted Markdown to LaTeX
- ci.yml: Add WebAssembly/Emscripten test
- BUILD.md: Add WebAssembly/Emscripten build instructions
- README.md: Updated Algorithms section

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 7.19-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Wed Jun 04 2025 Kim Walisch <walki@fedoraproject.org> - 7.19-2
- nth_prime_sieve.hpp: Add missing include guards
- Update ChangeLog

* Wed Jun 04 2025 Kim Walisch <walki@fedoraproject.org> - 7.19-1
- nth_prime.cpp: Add 128-bit nth_prime function
- nth_prime_sieve.hpp: New sieving algo for nth_prime(n)
- primecount.h: Improved 128-bit C API using portable pc_int128_t struct
- primecount.hpp: Improved 128-bit C++ API using portable pc_int128_t struct
- libprimecount.md: Add new 128-bit C/CPI API functions

* Sat May 17 2025 Kim Walisch <walki@fedoraproject.org> - 7.18-1
- Add CMake find_package(primecount) support
- libprimecount.md: Add CMake find_package(primecount) section
- PhiTiny.cpp: Reduce code bloat
- Move private header files from /include to /src
- src/CMakeLists.txt: Update for private header files in /src
- test/CMakeLists.txt: Update for private header files in /src
- Vector.hpp: Get rid of std::is_trivial which is deprecated in C++26
- Update to latest primesieve-12.9 library
- Update to latest libdivide-5.2.0 library

* Tue Apr 29 2025 Kim Walisch <walki@fedoraproject.org> - 7.17-2
- Sieve_pre_sieve.hpp: Improved pre-sieving using primes ≤ 71

* Mon Apr 28 2025 Kim Walisch <walki@fedoraproject.org> - 7.17-1
- Sieve_pre_sieve.hpp: Improved pre-sieving using primes ≤ 37
- Pre-sieving speeds up S2_hard and D algorithms by up to 5%
- README.md: Fix Markdown math formulas
- Hard-Special-Leaves.md: Fix Markdown math formulas
- Update to primesieve-12.8 library

* Tue Apr 01 2025 Kim Walisch <walki@fedoraproject.org> - 7.16-1
- fast_div.hpp: Fix "Warning: mnemonic suffix used with `div'"
- libdivide.h: Fix "Warning: mnemonic suffix used with `div'"
- LoadBalancerS2.cpp: Tune load balancing
- LoadBalancerAC.cpp: Tune load balancing
- primecount-internal.hpp: Update default CPU cache sizes
- Sieve.cpp: Improve count balancing
- Sieve.cpp: Add multiarch count methods
- Sieve.hpp: New multiarch count methods
- D.cpp: Runtime dispatching changes
- D_multiarch_avx512.cpp: New file
- D_multiarch_arm_sve.cpp: New file
- S2_hard.cpp: Runtime dispatching changes
- S2_hard_multiarch_avx512.cpp: New file
- S2_hard_multiarch_arm_sve.cpp: New file

* Mon Mar 03 2025 Kim Walisch <walki@fedoraproject.org> - 7.15-2
- multiarch_arm_sve.cmake: Update to latest ARM SVE code

* Mon Mar 03 2025 Kim Walisch <walki@fedoraproject.org> - 7.15-1
- Sieve.hpp: Improve ARM SVE bit counting algorithm
- multiarch_arm_sve.cmake: Improve ARM SVE detection
- src/arch/arm/sve.cpp: Detect ARM SVE instruction set
- Update to libprimesieve-12.7

* Sat Jan 18 2025 Fedora Release Engineering <releng@fedoraproject.org> - 7.14-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Wed Jul 31 2024 Kim Walisch <walki@fedoraproject.org> - 7.14-1
- Fix libdivide.h issue with GCC 15.
- Improve AVX512 code.
- Improve ARM SVE code.

* Fri Jul 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 7.13-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Wed Apr 17 2024 Kim Walisch <walki@fedoraproject.org> - 7.13-1
- CMakeLists.txt: New WITH_MULTIARCH option (default ON).
- Sieve.hpp: New AVX512 popcount algorithm for x86 CPUs.
- Sieve.hpp: New ARM SVE popcount algorithm.
- int128.cmake: Improve int128_t support for Windows.
- OpenMP.cmake: Improve LLVM/Clang OpenMP detection.
- Add preliminary MSVC 128-bit support.

* Tue Apr 02 2024 Kim Walisch <walki@fedoraproject.org> - 7.12-1
- On x86 CPUs check using CPUID if CPU supports POPCNT
- CMakeLists.txt: Remove WITH_POPCNT=OFF option
- New dynamic/adaptive load balancing for AC algorithm
- LogarithmicIntegral.cpp: Fix infinite loop on Linux i386
- RiemannR.cpp: Fix infinite loop on Linux i386
- RiemannR.cpp: Faster and simpler RiemannR_inverse(x)

* Tue Mar 12 2024 Kim Walisch <walki@fedoraproject.org> - 7.11-1
- CMakeLists.txt: Detect Apple Silicon CPUs
- Fix musl libc issue in test/iroot.cpp
- Speed up test/Li.cpp
- Faster RiemannR(x) and RiemannR_inverse(x) implementations
- Renamed option --Ri to -R or --RiemannR
- Renamed option --Ri-inverse to --RiemannR-inverse
- Detect incompatible command-line options
- Increase pi(x) cache size to 2 KiB

* Mon Feb 19 2024 Kim Walisch <walki@fedoraproject.org> - 7.10-5
- Rebuild required because of primesieve-12.0 release

* Fri Jan 26 2024 Fedora Release Engineering <releng@fedoraproject.org> - 7.10-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sun Jan 21 2024 Fedora Release Engineering <releng@fedoraproject.org> - 7.10-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Thu Jan 11 2024 Kim Walisch <walki@fedoraproject.org> - 7.10-2
- Fix source archive name, must be primecount-X.Y.tar.gz

* Thu Jan 11 2024 Kim Walisch <walki@fedoraproject.org> - 7.10-1
- Improve CMake libatomic detection
- Fix potential integer overflows in Li_inverse(x) and Ri_inverse(x)
- Added new internal nth_prime_approx(n)

* Fri Jul 21 2023 Fedora Release Engineering <releng@fedoraproject.org> - 7.9-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Tue Jul 04 2023 Kim Walisch <walki@fedoraproject.org> - 7.9-2
- Fix Appveyor CI tests

* Mon Jul 03 2023 Kim Walisch <walki@fedoraproject.org> - 7.9-1
- Add more unit tests

* Tue Mar 28 2023 Kim Walisch <walki@fedoraproject.org> - 7.8-2
- Updated test/pi_gourdon.cpp and test/pi_deleglise_rivat.cpp

* Tue Mar 28 2023 Kim Walisch <walki@fedoraproject.org> - 7.8-1
- Fix integer overflow in pi(x) for x <= -2^63

* Sun Mar 26 2023 Kim Walisch <walki@fedoraproject.org> - 7.7-2
- Fix -Wstrict-prototypes warning in test/api_c.c

* Sun Mar 26 2023 Kim Walisch <walki@fedoraproject.org> - 7.7-1
- Version 7.7
- Fix primecount_pi(-1) crash
- Fix GCC/Clang -Wstrict-prototypes warnings

* Fri Jan 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 7.6-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Mon Dec 12 2022 Jerry James <loganjerry@gmail.com> - 7.6-3
- Convert License tag to SPDX

* Wed Dec 07 2022 Kim Walisch <walki@fedoraproject.org> - 7.6-3
- Use primecount-7.6.tar.gz archive released on GitHub

* Wed Dec 07 2022 Kim Walisch <walki@fedoraproject.org> - 7.6-2
- Use latest primecount archive from GitHub

* Wed Dec 07 2022 Kim Walisch <walki@fedoraproject.org> - 7.6-1
- Version 7.6
- Add missing <string_view> header in print.hpp

* Wed Dec 07 2022 Kim Walisch <walki@fedoraproject.org> - 7.5-1
- Version 7.5
- Requires libprimesieve-11

* Fri Jul 22 2022 Fedora Release Engineering <releng@fedoraproject.org> - 7.4-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Fri Jul  8 2022 Jerry James <loganjerry@gmail.com> - 7.4-1
- Version 7.4

* Tue May  3 2022 Jerry James <loganjerry@gmail.com> - 7.3-1
- Version 7.3

* Fri Jan 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 7.2-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Sat Dec 11 2021 Jerry James <loganjerry@gmail.com> - 7.2-1
- Version 7.2

* Thu Aug 19 2021 Jerry James <loganjerry@gmail.com> - 7.1-1
- Version 7.1
- Enable LTO on ppc64le

* Fri Jul 23 2021 Fedora Release Engineering <releng@fedoraproject.org> - 7.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Thu Jun 17 2021 Jerry James <loganjerry@gmail.com> - 7.0-1
- Version 7.0

* Sat Mar 20 2021 Jerry James <loganjerry@gmail.com> - 6.4-1
- Version 6.4

* Fri Mar  5 2021 Jerry James <loganjerry@gmail.com> - 6.3-1
- Version 6.3

* Wed Jan 27 2021 Fedora Release Engineering <releng@fedoraproject.org> - 6.2-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Fri Jan  8 2021 Jerry James <loganjerry@gmail.com> - 6.2-1
- Version 6.2

* Wed Sep 30 2020 Jerry James <loganjerry@gmail.com> - 6.1-1
- Version 6.1

* Sat Aug 01 2020 Fedora Release Engineering <releng@fedoraproject.org> - 6.0-3
- Second attempt - Rebuilt for
  https://fedoraproject.org/wiki/Fedora_33_Mass_Rebuild

* Tue Jul 28 2020 Fedora Release Engineering <releng@fedoraproject.org> - 6.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_33_Mass_Rebuild

* Sun Mar 22 2020 Jerry James <loganjerry@gmail.com> - 6.0-1
- Version 6.0

* Thu Jan 30 2020 Fedora Release Engineering <releng@fedoraproject.org> - 5.3-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_32_Mass_Rebuild

* Mon Jan 20 2020 Jerry James <loganjerry@gmail.com> - 5.3-1
- Version 5.3

* Mon Nov 18 2019 Jerry James <loganjerry@gmail.com> - 5.2-1
- Version 5.2
- Drop all patches
- Building man page now needs asciidoc instead of help2man

* Fri Sep 20 2019 Jerry James <loganjerry@gmail.com> - 5.1-2
- Add justifications in the patch files
- Generate a man page with help2man

* Thu Sep 19 2019 Jerry James <loganjerry@gmail.com> - 5.1-1
- Initial RPM
