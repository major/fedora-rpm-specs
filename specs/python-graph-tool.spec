# Even with debugging symbols disabled entirely, memory usage for compiling
# e.g. src/graph/inference/blockmodel/layered_overlap/multilevel_mcmc.cc
# exceeds 20 GB for the compiler (cc1plus) on x86_64, while the associated
# assembler (as) process takes another GB.
%global _smp_tasksize_proc 24576

# Even tracking reduced debugging symbols (-g1) would cause memory requirements
# to roughly double to around 40 GB for the compiler (cc1plus) on the most
# demanding translation units, plus perhaps 8 GB more for the associated
# assembler (as) process. This exceeds the total memory of some koji builders,
# so we have no choice but to omit debuginfo entirely (-g0).
%global debug_package %{nil}

# Use the system copy of Bliss? We need the exact same version that is
# vendored, and it must be compiled without GMP support. Currently, the version
# matches (which is likely to be difficult to ensure in the long term) but the
# package is built with GMP suppport, so we must use the bundled copy. See:
# https://git.skewed.de/count0/graph-tool/-/work_items/860#note_6034
%bcond system_bliss 0

# Use the system copy of Eigen?
#
# We must use the bundled copy until the system copy contains the fix
# https://gitlab.com/libeigen/eigen/-/commit/358ff05765bb669d96999853653f548cf02428c6;
# see src/bundled/eigen/README.txt.
%bcond system_eigen 0

# Use the system copy of nauty/Traces? We need nautyTL, i.e., from
# https://pallini.di.uniroma1.it/Guide.html, 16. Installing nauty and Traces:
#   nautyL: WORDSIZE = 64, unlimited MAXN
# where nautyTL is the version compiled with thread-local storage enabled. See:
# https://git.skewed.de/count0/graph-tool/-/work_items/860#note_6034
%bcond system_nauty 1

Name:           python-graph-tool
Version:        4.8
Release:        %autorelease
Summary:        Efficient network analysis tool written in Python

# The entire source is LGPL-3.0-or-later, except:
#   - Apache-2.0:
#       src/bundled/nauty/, only if the system_nauty bcond is disabled
#   - BSL-1.0:
#       src/bundled/boost-workaround/
#       src/graph/io/dot_parser.{cc,hh}
#   - LGPL-3.0-only:
#       src/bundled/bliss/, only if the system_bliss bcond is disabled
#   - LGPL-3.0-or-later AND BSL-1.0:
#       src/graph/fast_vector_property_map.hh
#       src/graph/graph_filtered.hh
#       src/graph/graph_reverse.hh
#   - LGPL-3.0-or-later AND BSD-3-Clause:
#       src/graph_tool/collection/small.py
#   - Apache-2.0 AND BSD-3-Clause AND Minpack AND MPL-2.0:
#       src/bundled/eigen, only if the system_bliss bcond is disabled; but if
#       the bcond is enabled, we get the same license terms from the system
#       library, since we treat header-only libraries as static
# Additionally, the following libraries are header-only and are therefore
# treated as static libraries; their licenses do contribute to that of the
# binary RPMs:
#   - CGAL is: LGPL-3.0-or-later AND GPL-3.0-or-later AND BSL-1.0 AND MIT
#     (and possibly a few tiny bits of other things – this package could use a
#     good license audit – but it is a sprawling package, and the preceding
#     expression is slightly better than the one it currently carries)
#   - pcg-cpp is: MIT OR Apache-2.0
License:        LGPL-3.0-or-later %{shrink:
    AND Apache-2.0
    AND BSL-1.0
    AND BSD-3-Clause
    %{?!with_system_bliss:AND LGPL-3.0-only}
    AND GPL-3.0-or-later
    AND Minpack
    AND MIT
    AND MPL-2.0
    AND (MIT OR Apache-2.0)
    }
# Additionally, the following are under other licenses but do not contribute to
# the licenses of the binary RPMs:
#   - FSFAP-no-warranty-disclaimer:
#       m4/ax_boost_base.m4
#       m4/ax_boost_context.m4
#       m4/ax_boost_coroutine.m4
#       m4/ax_boost_iostreams.m4
#       m4/ax_boost_json.m4
#       m4/ax_boost_regex.m4
#       m4/ax_boost_thread.m4
#       m4/ax_cxx_compile_stdcxx.m4
#       m4/ax_lib_cgal_core.m4
#       m4/ax_python_module.m4
#   - FSFUL AND FSFULLR AND FSFULLRWD AND
#     GPL-2.0-or-later WITH Autoconf-exception-generic AND
#     GPL-2.0-or-later WITH Libtool-exception:
#       aclocal.m4
#   - FSFUL AND GPL-2.0-or-later WITH Libtool-exception (and perhaps
#     LGPL-3.0-or-later due to being derived from configure.ac, and perhaps
#     some of the other licenses of the various .m4 files and other
#     autotools-related files as well):
#       configure
#   - FSFULLRWD: Makefile.in
#   - GPL-2.0-or-later WITH Autoconf-exception-generic:
#       build-aux/compile
#       build-aux/depcomp
#       build-aux/missing
#       build-aux/py-compile
#   - GPL-2.0-or-later WITH Autoconf-exception-macro
#       m4/ax_boost_graph.m4
#   - GPL-2.0-or-later WITH Libtool-exception AND
#     MIT AND GPL-2.0-or-later:
#       build-aux/ltmain.sh
#   - GPL-3.0-or-later WITH Autoconf-exception-generic-3.0:
#       build-aux/config.guess
#       build-aux/config.sub
#   - GPL-3.0-or-later WITH Autoconf-exception-macro
#       m4/ax_create_pkgconfig_info.m4
#       m4/ax_openmp.m4
#       m4/ax_python_devel.m4
#   - X11 AND LicenseRef-Fedora-Public-Domain: build-aux/install-sh
SourceLicense:  %{shrink:
    %{license}
    AND Apache-2.0
    AND FSFAP-no-warranty-disclaimer
    AND FSFUL
    AND FSFULLR
    AND FSFULLRWD
    AND GPL-2.0-or-later WITH Autoconf-exception-generic
    AND GPL-2.0-or-later WITH Autoconf-exception-macro
    AND GPL-2.0-or-later WITH Libtool-exception
    AND GPL-3.0-or-later WITH Autoconf-exception-generic-3.0
    AND GPL-3.0-or-later WITH Autoconf-exception-macro
    %{?with_system_bliss:AND LGPL-3.0-only}
    AND X11
    }
URL:            https://graph-tool.skewed.de/
Source:         https://downloads.skewed.de/graph-tool/graph-tool-%{version}.tar.bz2

# Note that upstream sets the optimization flag -O3. Per
# https://docs.fedoraproject.org/en-US/packaging-guidelines/#_compiler_flags,
# we should normally patch this out in order to fully respect the system
# default compiler flags. However, upstream writes in
# https://git.skewed.de/count0/graph-tool/-/blob/release-2.86/configure.ac#L67-L69:
#
#   Enforce -O3. It makes a substantial difference, e.g. 12x speed improvement
#   over -O2 in benchmarks.
#
# It’s not obvious how we should validate upstream’s claim with downstream
# benchmarking; nevertheless, we consider it adequate justification for
# allowing -O3.

# https://fedoraproject.org/wiki/Changes/EncourageI686LeafRemoval
ExcludeArch:    %{ix86}

# We need this because the Python extensions’ filenames begin with “lib”.
%global __provides_exclude_from ^%{python3_sitearch}/graph_tool/.*\\.so$

BuildRequires:  make
BuildRequires:  git-core
BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  libtool
BuildRequires:  gawk

%global _description %{expand:
Graph-tool is an efficient Python module for manipulation and statistical
analysis of graphs (a.k.a. networks). Contrary to most other python modules
with similar functionality, the core data structures and algorithms are
implemented in C++, making extensive use of template metaprogramming, based
heavily on the Boost Graph Library. This confers it a level of performance that
is comparable (both in memory usage and computation time) to that of a pure
C/C++ library.

Please refer to https://graph-tool.skewed.de/static/doc/index.html for
documentation.}

%description %_description


%package -n python3-graph-tool
Summary:        %{summary}

%if %{with system_bliss}
BuildRequires:  bliss-devel
%endif
BuildRequires:  boost-devel
BuildRequires:  boost-python3-devel
BuildRequires:  CGAL-devel
# CGAL is header-only since version 5.4.0, so we must BR the virtual -static
# subpackage for tracking, per Fedora guidelines
BuildRequires:  CGAL-static
BuildRequires:  pkgconfig(cairomm-1.16)
%if %{with system_eigen}
BuildRequires:  (pkgconfig(eigen3) with eigen3-static)
%endif
BuildRequires:  pkgconfig(expat)
BuildRequires:  gcc-c++
BuildRequires:  gmp-devel
BuildRequires:  gtk3-devel
BuildRequires:  pkgconfig(liblzma)
%if %{with system_nauty}
BuildRequires:  libnauty-devel
%endif
BuildRequires:  pkgconfig(libzstd)
BuildRequires:  python3-devel
BuildRequires:  %{py3_dist scipy}
BuildRequires:  %{py3_dist numpy}
BuildRequires:  %{py3_dist pycairo}
BuildRequires:  python3-cairo-devel
BuildRequires:  %{py3_dist matplotlib}
BuildRequires:  pcg-cpp-static
# “enables the parallel algorithms of CGAL”
BuildRequires:  pkgconfig(tbb)
BuildRequires:  pkgconfig(tbbmalloc)

BuildRequires:  python3-gobject
Requires:       python3-gobject

Recommends:     %{py3_dist pycairo}
Recommends:     %{py3_dist matplotlib}

Provides:       graph-tool%{?_isa} = %{version}-%{release}

%if %{without system_bliss}
# From Makefile.am:
#   Vendored copy of bliss 0.77 (https://users.aalto.fi/~tjunttil/bliss/),
#   unmodified, linked into libgraph_tool_structure
Provides:       bundled(bliss) = 0.77
%endif

%if %{without system_nauty}
# From Makefile.am:
#   Vendored subset of nauty and Traces 2.9.3
#   (https://pallini.di.uniroma1.it/), compiled as C with thread-local storage
#   (see src/bundled/nauty/README.txt), linked into libgraph_tool_structure
Provides:       bundled(nauty) = 2.9.3
%endif

%if %{without system_eigen}
# From Makefile.am (see also src/bundled/eigen/README.txt):
#   Vendored copy of the headers of Eigen 5.0.1 (https://eigen.tuxfamily.org/),
#   and of its MatrixFunctions module of unsupported/, with a fix of the
#   approximate minimum degree ordering (see src/bundled/eigen/README.txt),
#   installed with the headers of graph-tool, unless the headers of the system
#   are used (--with-system-eigen)
Provides:       bundled(eigen3) = 5.0.1
%endif

%description -n python3-graph-tool %_description


%package -n python3-graph-tool-devel
Summary:        %{summary}

# This package does not contain compiled binaries, so its license does not
# include the licenses of header-only “static” dependencies. The headers of
# pcg-cpp are “re-exposed” in this package, but it uses symbolic links rather
# than installing additional copies. Additionally, no .py source files are
# included.
License:        LGPL-3.0-or-later AND BSL-1.0

Requires:       python3-graph-tool%{?_isa} = %{version}-%{release}
# Since this header-only package is re-exposed as part of the extension API,
# dependent packages should ideally also BuildRequire pcg-cpp-static for
# tracking, per guidelines.
Requires:       pcg-cpp-devel

Provides:       graph-tool-devel%{?_isa} = %{version}-%{release}

%description -n python3-graph-tool-devel %_description


%prep
%autosetup -S git -n graph-tool-%{version}
# Remove shebangs from non-script sources
#
# The pattern of selecting files before modifying them with sed keeps us from
# unnecessarily discarding the original mtimes on unmodified files.
find 'src' -type f -name '*.py' \
    -exec gawk '/^#!/ { print FILENAME }; { nextfile }' '{}' '+' |
  xargs --no-run-if-empty --verbose sed --regexp-extended --in-place \
      '1{/^#!/d}'

# Unbundle pcg-cpp. To avoid having to patch the Makefiles, we use symbolic
# links from the original locations. Note that these are followed when the
# extension API headers are installed, so we need to re-create them afterwards.
rm --verbose src/bundled/pcg-cpp/include/*
ln --symbolic --verbose \
    '%{_includedir}/pcg_extras.hpp' \
    '%{_includedir}/pcg_random.hpp' \
    '%{_includedir}/pcg_uint128.hpp' \
    'src/bundled/pcg-cpp/include/'

%if %{with system_bliss}
rm --recursive --verbose src/bundled/bliss
sed --regexp-extended --in-place \
    '/^[[:blank:]]*src\/bundled\/bliss\/[^[:blank:]]+([[:blank:]]+\\)/d' \
    Makefile.am
%endif
%if %{with system_nauty}
rm --recursive --verbose src/bundled/nauty
sed --regexp-extended --in-place \
    '/^[[:blank:]]*src\/bundled\/nauty\/[^[:blank:]]+([[:blank:]]+\\)/d' \
    Makefile.am
%endif

# Remove assets for HTML documentation to prove that they are not installed. We
# are most particularly concerned with fonts (in WOFF2 format). To avoid having
# to patch build-system files that explicitly list these assets and expect them
# to exist, we truncate the files to zero length rather than deleting them.
find doc/_static -type f -print -execdir truncate --size=0 '{}' '+'


%conf
./autogen.sh

# We get a few thousand warnings like:
#   warning: 'always_inline' attribute does not apply to types [-Wattributes]
# and since each is very verbose, with a lot of context, the build log explodes
# to many gigabytes, which ends up failing the build. Disable this class of
# warnings as a pragmatic matter.
export CXXFLAGS="${CXXFLAGS-} -Wno-attributes"

# We must reluctantly omit debugging symbols entirely. See the comments at the
# top of this spec file for justification.
export CXXFLAGS="$(
  printf '%s\n' "${CXXFLAGS-}" | sed -r 's/(^| )-g($| )/\1-g0\2/'
)"

%configure \
    --with-python-module-path=%{python3_sitearch} \
    --with-boost-libdir=%{_libdir} \
    %{?with_system_bliss:--with-system-bliss} \
    %{?with_system_nauty:--with-system-nauty=nautyTL} \
    --enable-tbb=yes \
    --enable-debug


%build
%make_build

# Provide Python metadata
%global graph_tool_distinfo graph_tool-%{version}.dist-info
mkdir %{graph_tool_distinfo}
cat > %{graph_tool_distinfo}/METADATA << EOF
Metadata-Version: 2.1
Name: graph-tool
Version: %{version}
Requires-dist: numpy
Requires-dist: scipy
EOF
echo rpm > %{graph_tool_distinfo}/INSTALLER


%install
%make_install

# Remove installed doc sources
rm --recursive %{buildroot}/%{_datadir}/doc/graph-tool

# Restore symbolic links that were followed in “wheelification”
ln --symbolic --verbose --force \
    '%{_includedir}/pcg_extras.hpp' \
    '%{_includedir}/pcg_random.hpp' \
    '%{_includedir}/pcg_uint128.hpp' \
    '%{buildroot}%{python3_sitearch}/graph_tool/include/pcg-cpp/'

# Install Python metadata
cp --archive %{graph_tool_distinfo} %{buildroot}%{python3_sitearch}


%check
# https://graph-tool.skewed.de/static/docs/stable/modules.html
%{py3_check_import %{shrink:
    graph_tool
    graph_tool.centrality
    graph_tool.clustering
    graph_tool.collection
    graph_tool.correlations
    graph_tool.dynamics
    graph_tool.draw
    graph_tool.flow
    graph_tool.generation
    graph_tool.inference
    graph_tool.search
    graph_tool.spectral
    graph_tool.stats
    graph_tool.structure
    graph_tool.util
    }}


%files -n python3-graph-tool
%license COPYING src/bundled/boost-workaround/LICENSE_1_0.txt
%doc README.md ChangeLog AUTHORS
%{python3_sitearch}/graph_tool/
%{python3_sitearch}/%{graph_tool_distinfo}/
%exclude %{python3_sitearch}/graph_tool/include/


%files -n python3-graph-tool-devel
%{python3_sitearch}/graph_tool/include/
%{_libdir}/pkgconfig/graph-tool-py%{python3_version}.pc
%{_libdir}/pkgconfig/graph-tool-py.pc


%changelog
%autochangelog
