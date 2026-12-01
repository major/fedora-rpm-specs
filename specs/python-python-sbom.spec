# Not yet packaged: python-jsonschema-rs
%bcond jsonschema_rs 0
# Not yet packaged: python-spdx-tools
%bcond spdx_tools 0

# Can we support the “validate” extra?
%bcond validate %[ %{with jsonschema_rs} && %{with spdx_tools} ]

# This package is called python-python-sbom rather than python-sbom because
# there is a conflicting project https://pypi.org/project/sbom/ that could
# potentially be packaged as python-sbom. The import name of
# https://pypi.org/project/python-sbom/ is actually python_sbom, not just sbom,
# which suggests that upstream is aware of the other project and has made an
# effort to avoid confusion. See “apply best judgment”:
# https://docs.fedoraproject.org/en-US/packaging-guidelines/Python/#_library_naming
Name:           python-python-sbom
Version:        0.5.0
Release:        %autorelease
Summary:        SBOMs for Python distributions: write PEP 770 CycloneDX SBOMs into wheels

# From README.md:
#
#   python-sbom's own code is under the MIT license. The wheel and source
#   distribution also ship the schema files `python-sbom validate` checks
#   documents against, unmodified from CycloneDX/specification, under the
#   Apache-2.0 license. The package metadata covers both, so its license
#   expression is `MIT AND Apache-2.0`.
#
# Apache-2.0-licensed schemata are in src/python_sbom/_validate/schemas/.
License:        MIT AND Apache-2.0
URL:            https://github.com/tox-dev/python-sbom
Source:         %{url}/archive/%{version}/python-sbom-%{version}.tar.gz

BuildSystem:    pyproject
BuildOption(install): --assert-license python_sbom
BuildOption(generate_buildrequires): --extras hatch
BuildOption(generate_buildrequires): --extras pdm
BuildOption(generate_buildrequires): --extras setuptools
# Even if we cannot package the extra due to some missing dependencies, the
# remaining dependencies (currently: license-expresssion) are still useful for
# testing.
BuildOption(generate_buildrequires): --extras validate
BuildOption(generate_buildrequires): --dependency-groups test

# Additional test dependencies:
BuildRequires:  git-core

BuildArch:      noarch

%global common_description %{expand:
Software bills of materials (SBOMs) for Python distributions. python-sbom
writes a CycloneDX SBOM into every wheel you build, where PEP 770 (a Python
Enhancement Proposal) tells installers to keep it. The SBOM records your
project, the runtime dependencies it declares, any wheels it bundles, and the
build toolchain, and a rebuild with the same inputs reproduces it byte for
byte.}

%description %{common_description}


%package -n python3-python-sbom
Summary:        %{summary}

%description -n python3-python-sbom %{common_description}


%pyproject_extras_subpkg --name python3-python-sbom hatch
%pyproject_extras_subpkg --name python3-python-sbom pdm
%pyproject_extras_subpkg --name python3-python-sbom setuptools
%if %{with validate}
%pyproject_extras_subpkg --name python3-python-sbom validate
%endif


%prep -a
# https://docs.fedoraproject.org/en-US/packaging-guidelines/Python/#_linters
%pyproject_patch_dependency covdefaults:ignore
%pyproject_patch_dependency pytest-cov:ignore
%if %{without jsonschema_rs}
%pyproject_patch_dependency jsonschema-rs:ignore
%endif
%if %{without spdx-tools}
%pyproject_patch_dependency spdx-tools:ignore
%endif
# Upstream wants pytest-mock 3.16; we only have 3.15.1 for now.
# https://bugzilla.redhat.com/show_bug.cgi?id=2542129
%pyproject_patch_dependency pytest-mock:set_lower:3.15.1

%if %{defined fc45}
# Make do with older versions of a few dependencies. We can’t absolutely
# guarantee that this has no unintended consequences, but tests pass, and a
# basically-functional python-sbom is much better than none at all.
%pyproject_patch_dependency hatchling:set_lower:1.31
%pyproject_patch_dependency installer:set_lower:1.0.1
%pyproject_patch_dependency packaging:set_lower:26.2
%endif


%generate_buildrequires -p
export SETUPTOOLS_SCM_PRETEND_VERSION='%{version}'


%build -p
export SETUPTOOLS_SCM_PRETEND_VERSION='%{version}'


%check -a
%pyproject_verify_license

# From tox.toml: “each example builds with a backend of its own, which only its
# example environment installs”
x="${x-} --ignore=tests/examples"

%if %{without jsonschema_rs}
x="${x-} --ignore=tests/_formats/test_spdx.py"
x="${x-} --ignore=tests/_model/test_iri.py"
k="${k-}${k+ and }not test_closure_reports_private_member_types"
k="${k-}${k+ and }not test_closure_reports_private_type_with_unresolved_hints"
k="${k-}${k+ and }not test_hook_only_reaches_public_types"
k="${k-}${k+ and }not test_public_types_only_reach_public_types"
%endif
%if %{without spdx_tools}
x="${x-} --ignore=tests/_validate/test_schemas.py"
%endif
%if %{without validate}
# E           python_sbom._errors.MissingExtraError: validation needs the
#             validate extra: pip install 'python-sbom[validate]'
k="${k-}${k+ and }not test_archive_bundled_wheel_judged_wherever_it_sits"
k="${k-}${k+ and }not test_archive_document_validates"
k="${k-}${k+ and }not test_backend_object_reference"
k="${k-}${k+ and }not test_cargo_cyclonedx_sbom_is_checked"
k="${k-}${k+ and }not test_component_cap_can_be_lowered"
k="${k-}${k+ and }not test_component_cap_can_be_raised"
k="${k-}${k+ and }not test_component_cap_counts_nested_components"
k="${k-}${k+ and }not test_component_without_bom_ref"
k="${k-}${k+ and }not test_deep_nesting_is_reported"
k="${k-}${k+ and }not test_document_at_the_size_limit_is_parsed"
k="${k-}${k+ and }not test_duplicate_refs"
k="${k-}${k+ and }not test_duplicate_refs_in_other_tools_documents"
k="${k-}${k+ and }not test_every_sbom_is_checked"
k="${k-}${k+ and }not test_formula_without_workflows"
k="${k-}${k+ and }not test_json_file"
k="${k-}${k+ and }not test_json_file_component_cap"
k="${k-}${k+ and }not test_license_policy"
k="${k-}${k+ and }not test_linked_sbom_validates"
k="${k-}${k+ and }not test_missing_fields"
k="${k-}${k+ and }not test_nesting_too_deep_to_parse_is_reported"
k="${k-}${k+ and }not test_non_finite_document_is_rejected"
k="${k-}${k+ and }not test_non_finite_numbers_are_rejected"
k="${k-}${k+ and }not test_not_json"
k="${k-}${k+ and }not test_not_utf8"
k="${k-}${k+ and }not test_other_tools_documents_get_the_schema_check_alone"
k="${k-}${k+ and }not test_oversized_sbom_is_reported_and_the_rest_checked"
k="${k-}${k+ and }not test_repeated_dependency_entry_cannot_hide_an_invalid_one"
k="${k-}${k+ and }not test_root_must_depend_on_components"
k="${k-}${k+ and }not test_sbom_not_utf8_is_reported_and_the_rest_checked"
k="${k-}${k+ and }not test_sbom_of_every_dist_info_is_checked"
k="${k-}${k+ and }not test_sbom_the_default_cap_admits"
k="${k-}${k+ and }not test_sboms_are_held_one_at_a_time"
k="${k-}${k+ and }not test_schema_valid_variations_pass"
k="${k-}${k+ and }not test_schema_violation"
k="${k-}${k+ and }not test_serial_is_required"
k="${k-}${k+ and }not test_spdx_rendering_must_parse"
k="${k-}${k+ and }not test_spdx_rendering_must_validate"
k="${k-}${k+ and }not test_unexpected_error_is_reported"
k="${k-}${k+ and }not test_unknown_dependency_refs"
k="${k-}${k+ and }not test_valid"
k="${k-}${k+ and }not test_validate_default_cap_admits_thousands"
k="${k-}${k+ and }not test_validate_directory"
k="${k-}${k+ and }not test_validate_max_components_sets_the_cap"
k="${k-}${k+ and }not test_wheel_carries_valid_sbom"
k="${k-}${k+ and }not test_workflow_must_reference_tools"
%endif

# Looks for a hard-coded /usr/bin/python-sbom; doesn’t respect PATH
k="${k-}${k+ and }not test_console_script"

# Several tests are affected (broken) by SOURCE_DATE_EPOCH.
unset SOURCE_DATE_EPOCH

%pytest ${x-} -k "${k-}" -rs --verbose


%files -n python3-python-sbom -f %{pyproject_files}
%doc README.md

%{_bindir}/python-sbom


%changelog
%autochangelog
