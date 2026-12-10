%bcond bootstrap 0
%bcond tests %{without bootstrap}

Name:           python-virtualenv
Version:        21.15.6
Release:        %autorelease
Summary:        Tool to create isolated Python environments

License:        MIT
URL:            http://pypi.python.org/pypi/virtualenv
Source:         %{pypi_source virtualenv}

# Add /usr/share/python-wheels to extra_search_dir
Patch:          rpm-wheels.patch

# Restore support for Python 3.6 virtual environments
# This also requires a similar patch for python-discovery
Patch:          python3.6.patch

BuildArch:      noarch

BuildRequires:  python3-devel

%if %{with tests}
BuildRequires:  fish
BuildRequires:  tcsh
BuildRequires:  gcc
# from the [test] extra, but manually filtered, version bounds removed
BuildRequires:  python3-flaky
BuildRequires:  python3-packaging
BuildRequires:  python3-pytest
BuildRequires:  python3-pytest-env
#BuildRequires: python3-pytest-freezer -- not available, tests skipped
BuildRequires:  python3-pytest-mock
BuildRequires:  python3-pytest-randomly
BuildRequires:  python3-pytest-timeout
BuildRequires:  python3-setuptools
BuildRequires:  python3-time-machine
%endif

# RPM installed wheels
BuildRequires:  %{python_wheel_pkg_prefix}-pip-wheel >= 25.1
BuildRequires:  %{python_wheel_pkg_prefix}-setuptools-wheel >= 70.1
# python-wheel-wheel was only used on Python 3.8 which is retired from Fedora 42+
# python-wheel0.37-wheel is only used on Python 3.6 which is not used during the build

%global _description %{expand:
virtualenv is a tool to create isolated Python environments.
A subset of it has been integrated into the Python standard library under
the venv module. The venv module does not offer all features of this library,
to name just a few more prominent:

- is slower (by not having the app-data seed method),
- is not as extendable,
- cannot create virtual environments for arbitrarily installed Python versions
  (and automatically discover these),
- does not have as rich programmatic API (describe virtual environments
  without creating them).}

%description %_description


%package -n     python3-virtualenv
Summary:        Tool to create isolated Python environments

# Provide "virtualenv" for convenience
Provides:       virtualenv = %{version}-%{release}

# RPM installed wheels
Requires:       %{python_wheel_pkg_prefix}-pip-wheel >= 25.1
# Python 3.12 virtualenvs are created without setuptools,
# but the users can still do --setuptools=bundle to force them:
Requires:       %{python_wheel_pkg_prefix}-setuptools-wheel >= 70.1
# This is only needed for Python 3.6 virtual environments
Requires:       (%{python_wheel_pkg_prefix}-wheel0.37-wheel if python3.6)

%description -n python3-virtualenv %_description


%prep
%autosetup -p1 -n virtualenv-%{version}

# Remove the wheels provided by RPM packages
rm src/virtualenv/seed/wheels/embed/pip-*
rm src/virtualenv/seed/wheels/embed/setuptools-*

test ! -f src/virtualenv/seed/embed/wheels/*.whl

# Replace hardcoded path from rpm-wheels.patch by %%{python_wheel_dir}
# On Fedora, this should change nothing, but when building for RHEL9+, it will
sed -i "s|/usr/share/python-wheels|%{python_wheel_dir}|" src/virtualenv/util/path/_system_wheels.py

# Upstream pins filelock only to fix a CVE, yet it allows older versions for older Pythons
# https://github.com/pypa/virtualenv/commit/7c284221b4751388801355fc6ebaa2abe60427bd
# https://github.com/pypa/virtualenv/commit/31b5d31581df3e3a7bbc55e52568b26dd01b0d57
# We unpin it here, the CVE does not block us and filelock can be updated on its own.
sed -i 's/filelock>=3.24.2/filelock>=3.12.2/' pyproject.toml

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l virtualenv

%check
%pyproject_verify_license
%pyproject_check_import -e '*activate_this' -e '*windows*'
%if %{with tests}
# Skip tests which requires internet or some extra dependencies
# Requires internet:
# - test_download_*
# - test_can_build_c_extensions
# - test_create_distutils_cfg
# Uses disabled functionalities around bundled/embedded wheels:
# (these all need the --pip embed seeder or the embedded wheels which we remove)
# - test_wheel_*
# - test_embed_wheel_*
# - test_base_bootstrap_via_pip_invoke
# - test_acquire.py (whole file)
# - test_bundle.py (whole file)
# - test_creator_replaces_generated_file_links (uses --pip embed)
# In tests/unit/seed/embed/test_bootstrap_link_via_app_data.py,
# only the embed-wheel cases:
# - test_seed_link_via_app_data (indexes the now-empty BUNDLE_SUPPORT)
# - test_console_script_preserves_interpreter_path
# - test_pip_launcher_record_matches_contents
# - test_seed_image_build_direct_call, test_seed_image_build_replaces_leftovers
# - test_seed_metadata_* (cleanup/keeps_reseeding/unlinks_symlink)
# - test_symlink_seed_* (compiles/reports_compilation_failure)
# In tests/unit/seed/embed/test_pip_invoke.py, only the embed-wheel cases:
# - test_pip_invoke_uses_selected_wheel, test_pip_invoke_freeze_uses_version_pin
# - test_pip_reseed_installs_local_package, test_pip_reseed_keeps_*,
#   test_pip_reseed_replaces_*, test_pip_reseed_removes_previous_version_metadata,
#   test_pip_reseed_reports_process_failure
# Uses disabled functionalities around automatic updates:
# - test_periodic_update.py (whole file)
# We don't run the tests in an active virtual environment
# https://github.com/pypa/virtualenv/issues/2939#issuecomment-3384554583
# - test_py_info_cache_clear
# Fedora specifics (like unbundled discovery) make these fail:
# - test_module_entry_from_target_install builds a self-contained copy of
#   virtualenv plus its dependencies from each distribution's metadata and runs
#   it; in the Fedora build root the copy can't import its deps (the child dies
#   with "ModuleNotFoundError: No module named 'platformdirs'").
# - test_module_entry_removes_implicit_directory expects "python -m virtualenv"
#   to strip the implicit sys.path[0]; the Fedora pytest entry point runs under a
#   "-P" (safe path) shebang, so sys.flags.safe_path is True and virtualenv
#   intentionally keeps sys.path[0] in that case.
PIP_CERT=/etc/pki/ca-trust/extracted/pem/tls-ca-bundle.pem \
%pytest -vv -k "not test_bundle and \
                not test_acquire and \
                not test_periodic_update and \
                not test_wheel_ and \
                not test_embed_wheel_future_version_reuses_newest and \
                not test_embed_wheel_oldest_supported_is_present and \
                not test_download_ and \
                not test_can_build_c_extensions and \
                not test_base_bootstrap_via_pip_invoke and \
                not test_py_info_cache_clear and \
                not test_create_distutils_cfg and \
                not test_creator_replaces_generated_file_links and \
                not test_seed_link_via_app_data and \
                not test_console_script_preserves_interpreter_path and \
                not test_pip_launcher_record_matches_contents and \
                not test_seed_image_build_direct_call and \
                not test_seed_image_build_replaces_leftovers and \
                not test_seed_metadata_ and \
                not test_symlink_seed_ and \
                not test_pip_invoke_uses_selected_wheel and \
                not test_pip_invoke_freeze_uses_version_pin and \
                not test_pip_reseed_installs_local_package and \
                not test_pip_reseed_keeps_ and \
                not test_pip_reseed_replaces_ and \
                not test_pip_reseed_removes_previous_version_metadata and \
                not test_pip_reseed_reports_process_failure and \
                not test_module_entry_from_target_install and \
                not test_module_entry_removes_implicit_directory"
%endif

%files -n python3-virtualenv -f %{pyproject_files}
%doc README.md
%{_bindir}/virtualenv

%changelog
%autochangelog
