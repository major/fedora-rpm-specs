%bcond tests 1
# Sphinx-generated HTML documentation is not suitable for packaging; see
# https://bugzilla.redhat.com/show_bug.cgi?id=2006555 for discussion.
#
# We can generate PDF documentation as a substitute.
%bcond doc_pdf 1

# Latest (or only) version of LLVM supported upstream
%global llvm_major 22

Name:           python-llvmlite
Version:        0.50.0
%global srcversion %(echo '%{version}' | tr -d '~')
Release:        %{autorelease}
Summary:        Lightweight LLVM Python binding for writing JIT compilers

# The entire source is BSD-2-Clause, except:
#   - The bundled versioneer.py, and the _version.py it generates (which is
#     packaged) is LicenseRef-Fedora-Public-Domain. In later versions of
#     versioneer, this becomes CC0-1.0 and then Unlicense.
#     Public-domain text added to fedora-license-data in commit
#     830d88d4d89ee5596839de5b2c1f48426488841f:
#     https://gitlab.com/fedora/legal/fedora-license-data/-/merge_requests/210
#   - ffi/memorymanager.{h,cpp} are Apache-2.0 WITH LLVM-exception
License:        BSD-2-Clause %{shrink:
    AND Apache-2.0 WITH LLVM-exception
    AND LicenseRef-Fedora-Public-Domain
    }
# Additionally, the following does not affect the license of the binary RPMs:
#   - conda-recipes/appveyor/run_with_env.cmd is CC0-1.0; for distribution in
#     the source RPM, it is covered by “Existing uses of CC0-1.0 on code files
#     in Fedora packages prior to 2022-08-01, and subsequent upstream versions
#     of those files in those packages, continue to be allowed. We encourage
#     Fedora package maintainers to ask upstreams to relicense such files.”
#     https://gitlab.com/fedora/legal/fedora-license-data/-/issues/91#note_1151947383
SourceLicense:  %{license} AND CC0-1.0
URL:            https://llvmlite.readthedocs.io
%global forgeurl https://github.com/numba/llvmlite
Source:         %{forgeurl}/archive/v%{srcversion}/llvmlite-%{srcversion}.tar.gz

%if %{with tests}
BuildRequires:  %{py3_dist pytest}
%endif

BuildRequires:  llvm-devel(major) = %{llvm_major}
BuildRequires:  gcc-c++
BuildRequires:  cmake

%global _description %{expand:
llvmlite is a project originally tailored for Numba’s needs, using the
following approach:

  • A small C wrapper around the parts of the LLVM C++ API we need that are not
    already exposed by the LLVM C API.
  • A ctypes Python wrapper around the C API.
  • A pure Python implementation of the subset of the LLVM IR builder that we
    need for Numba.}

%description %_description

%package -n python3-llvmlite
Summary:        %{summary}

# ffi/memorymanager.{h,cpp} are copied from an unspecified version of LLVM
Provides:       bundled(llvm)

%description -n python3-llvmlite %_description

%package doc
Summary:        Documentation for %{name}

%if %{with doc_pdf}
BuildRequires:  make
BuildRequires:  %{py3_dist sphinx}
BuildRequires:  python3-sphinx-latex
BuildRequires:  latexmk
# See docs/environment.yml:
# The HTML theme is imported in conf.py even when not generating HTML
BuildRequires:  %{py3_dist sphinx_rtd_theme}
%endif

BuildArch:      noarch

%description doc
%{summary}.

%prep
%autosetup -n llvmlite-%{srcversion} -p1

# increase verbosity of tests to 2
sed --in-place 's/\(def run_tests.*verbosity=\)1/\12/' \
    llvmlite/tests/__init__.py

# Comment out to remove /usr/bin/env shebangs
# Can use something similar to correct/remove /usr/bin/python shebangs also
# find . -type f -name "*.py" -exec sed -i '/^#![  ]*\/usr\/bin\/env.*$/ d' {} 2>/dev/null ';'

# No network access
echo 'intersphinx_mapping.clear()' >> docs/source/conf.py

%generate_buildrequires
%pyproject_buildrequires

%build
# See docs/source/admin-guide/install.rst.
LLVM_CONFIG='%{_libdir}/llvm%{llvm_major}/bin/llvm-config'
export CMAKE_PREFIX_PATH="$("${LLVM_CONFIG}" --cmakedir)/../"
export LLVMLITE_SHARED=1
# https://cmake.org/cmake/help/latest/manual/cmake-env-variables.7.html
export VERBOSE=1
%pyproject_wheel

%if %{with doc_pdf}
%make_build --directory=docs latex SPHINXOPTS='-j%{?_smp_build_ncpus}'
%make_build --directory=docs/_build/latex LATEXMKOPTS='-quiet'
%endif

%install
%pyproject_install
%pyproject_save_files --assert-license llvmlite

%check
%pyproject_check_import --exclude=llvmlite.binding.libllvmlite
%if %{with tests}
%ifarch riscv64
# Disable JIT tests on riscv64 since that feature is not supported upstream
# yet. See: https://github.com/numba/llvmlite/issues/923
k="${k-}${k+ and }not (TestDylib and test_bad_library)"
k="${k-}${k+ and }not TestGlobalConstructors"
k="${k-}${k+ and }not TestMCJit"
k="${k-}${k+ and }not (TestObjectFile and test_add_object_file)"
k="${k-}${k+ and }not TestOrcLLJIT"
%endif
%ifarch %{ix86} s390x riscv64
# Test test_optsize_minsize fails on at least i686, s390x, and riscv64
# architectures: https://github.com/numba/llvmlite/issues/1449
k="${k-}${k+ and }not test_optsize_minsize"
%endif
%pytest --verbosity=2 -k "${k-}" llvmlite/tests
%endif

%files -n python3-llvmlite -f %{pyproject_files}
%doc CHANGE_LOG README.rst

%files doc
%license LICENSE LICENSE.thirdparty
%doc examples/
%if %{with doc_pdf}
%doc docs/_build/latex/llvmlite.pdf
%endif

%changelog
%autochangelog
