%bcond_without check
%global srcname seaborn

Name: python-%{srcname}
Version: 0.13.2
Release: %autorelease
Summary: Statistical data visualization in Python
# seaborn, external/kde.py (scipy): BSD-3-Clause
# external/husl.py, external/appdirs.py: MIT
# external/version.py (packaging): Apache-2.0 OR BSD-2-Clause
License: BSD-3-Clause AND MIT AND (Apache-2.0 OR BSD-2-Clause)

URL: http://seaborn.pydata.org/
Source0: %{pypi_source}
# Use system python-numpydoc
Patch1: seaborn-docscrape.patch
Patch2: seaborn-numpy-removals.patch
# pytest 9 compatibility
# Upstream commit: https://github.com/mwaskom/seaborn/commit/5023f2e.patch (rebased)
Patch3: pytest9.patch
# Fix test compatibility with Matplotlib 3.11
Patch4: https://github.com/mwaskom/seaborn/pull/3933.patch
Patch5: https://github.com/mwaskom/seaborn/pull/3934.patch
Patch6: https://github.com/mwaskom/seaborn/pull/3935.patch
BuildArch: noarch

BuildRequires: python3-devel

%global _description %{expand:
Seaborn is a library for making attractive and informative statistical
graphics in Python. It is built on top of matplotlib and tightly integrated
with the PyData stack, including support for numpy and pandas data structures
and statistical routines from scipy and statsmodels.}

%description %_description

%package -n python3-%{srcname}
Summary: %{summary}

BuildRequires: %{py3_dist flit_core}

%if %{with check}
BuildRequires: %{py3_dist numpydoc}
BuildRequires: %{py3_dist pytest}
%endif

Requires: %{py3_dist numpydoc}
# husl is dead upstream (renamed to hsluv) and seaborn maintains its own copy
Provides: bundled(python3dist(husl)) = 2.1.0
Provides: bundled(python3dist(appdirs)) = 1.4.4
# Only parts of these modules, version unknown
Provides: bundled(python3dist(packaging))
Provides: bundled(python3dist(scipy))
Recommends: %{py3_dist statsmodels}
## Not in fedora
##Recommends: _{py3_dist fastcluster}

%description -n python3-%{srcname} %_description

%prep
%autosetup -p1 -n %{srcname}-%{version}
rm seaborn/external/docscrape.py

%generate_buildrequires
%pyproject_buildrequires -x stats

%build
%pyproject_wheel

%install
%pyproject_install

%pyproject_save_files seaborn


%if %{with check}
%check
%pytest --deselect "tests/_core/test_plot.py::TestLabelVisibility::test_1d_column_wrapped" \
        --deselect "tests/_core/test_plot.py::TestLabelVisibility::test_1d_row_wrapped" \
        --deselect "tests/test_distributions.py::TestKDEPlotBivariate::test_weights"
%endif

%files -n python3-%{srcname} -f %{pyproject_files}
%doc README.md
%license licences/{APPDIRS,HUSL,PACKAGING,SCIPY}_LICENSE

%changelog
%autochangelog
