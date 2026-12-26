%global srcname aw-client
%global commit 168303d03d0e9abb97836aefe59e8ab5bbf3aad1
%global short_commit %(c=%{commit}; echo ${c:0:7})

Name:           python-%{srcname}
Version:        0.5.15^20261224.%{short_commit}
Release:        %autorelease
Summary:        Client library for ActivityWatch in Python

License:        MPL-2.0
URL:            https://github.com/ActivityWatch/aw-client
Source:         %{url}/archive/%{commit}/%{srcname}-%{short_commit}.tar.gz
Patch:          https://github.com/ActivityWatch/aw-client/pull/183.patch

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  python3dist(pytest)
#examples/test_load_dataframe.py:3: in <module>
#    import pandas as pd
#E   ModuleNotFoundError: No module named 'pandas'
BuildRequires:  python3dist(pandas)

%global _description %{expand:
Client library for ActivityWatch in Python.}

%description %{_description}

%package -n python3-%{srcname}
Summary:    %{summary}

%description -n python3-%{srcname} %{_description}

%prep
%autosetup -n %{srcname}-%{commit} -p1

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files aw_client

%check
# skip test_client.py due to a http connection error
# skip test_failqueue.py due to missing aw_server dependency
# skip test_sheets_calendar_resume_and_future_skip due to missing gspread dependency
# skip flaky test_merge_buckets because https://github.com/ActivityWatch/aw-client/issues/189
%pytest --ignore=tests/test_client.py \
        --ignore=tests/test_failqueue.py \
        --deselect=tests/test_working_hours.py::test_sheets_calendar_resume_and_future_skip \
        --deselect=tests/test_merge_buckets.py::test_merge_preserves_both_histories_then_deletes_source[PeeweeStorage] \
        --deselect=tests/test_merge_buckets.py::test_overlap_aborts_without_insert_or_delete[PeeweeStorage] \
        --deselect=tests/test_merge_buckets.py::test_insert_failure_retains_source[PeeweeStorage] \
        --deselect=ttests/test_merge_buckets.py::test_unverified_insert_retains_source[PeeweeStorage]

%files -n python3-%{srcname} -f %{pyproject_files}
%doc README.md
%license LICENSE.txt
%{_bindir}/aw-client

%changelog
%autochangelog
