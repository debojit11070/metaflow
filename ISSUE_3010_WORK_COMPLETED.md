# Issue #3010: Empty Environment Configuration Guard

**Issue:** Warn or prompt user when persisting an empty environment configuration in `metaflow configure`

**GitHub Issue Link:** https://github.com/netflix/metaflow/issues/3010

**Related PR:** #3014 (had critical issues that we fixed)

---

## Summary

Fixed a critical bug where `persist_env()` in `metaflow/cmd/configure_cmd.py` would silently overwrite `config.json` with an empty dictionary `{}`, effectively clearing the user's configuration without any warning.

**The fix adds:**
- Yellow warning when empty config is detected
- Interactive confirmation prompt in TTY environments (user can decline)
- Auto-abort in non-interactive environments (CI, piped stdin)
- Proper return values (True/False) to indicate success/failure
- Updated all 6 call sites to handle the return value

---

## What Was Wrong in PR #3014

The Greptile bot review identified **6 critical issues**:

1. **Callers ignored the False return value** — persist_env returned False on abort, but all 6 call sites discarded the return value, so the CLI would exit with code 0 even when the write failed
2. **Misleading success output in import_from** — printed "Configuration successfully read from" before persist_env, so if persist_env aborted, user saw success followed by abort
3. **None serialized as JSON null** — didn't normalize None to {}, causing `json.dump(None)` to write `null` instead of `{}`
4. **TTY detection bypassed Click's stream handling** — used `sys.stdin.isatty()` instead of Click's own helpers
5. **Brittle test teardown** — used `os.rmdir()` instead of `shutil.rmtree()`
6. **Missing mock setup in test** — test 11 relied on implicit MagicMock truthiness instead of explicit setup

---

## Changes Made

### 1. Updated `persist_env()` function in `metaflow/cmd/configure_cmd.py` (lines 83-126)

**Key improvements:**

```python
def persist_env(env_dict, profile):
    """
    Persist environment configuration to config.json.
    
    Returns:
        True if write succeeded, False if aborted (e.g., empty config in interactive mode)
    """
    # Normalize None to empty dict
    if env_dict is None:
        env_dict = {}
    
    path = get_config_path(profile)
    
    # Guard against empty configuration
    if not env_dict:
        echo(
            "\nWarning: The configuration to be saved is empty. "
            "This will overwrite any existing settings.",
            fg="yellow",
            bold=True,
        )
        
        # In interactive contexts (TTY), prompt for confirmation
        stdin_stream = click.get_text_stream("stdin")
        if stdin_stream.isatty():
            if not click.confirm("Do you want to proceed?", default=False):
                echo("Configuration save aborted. No changes were made.", fg="red")
                return False
        else:
            # In non-interactive contexts (CI, piped stdin), abort by default
            echo(
                "Configuration save aborted in non-interactive context. "
                "No changes were made.",
                fg="red",
            )
            return False
    
    with open(path, "w") as f:
        json.dump(env_dict, f, indent=4, sort_keys=True)

    echo("\nConfiguration successfully written to ", nl=False, bold=True)
    echo('"%s"' % path, fg="cyan")
    return True
```

**Fixes applied:**
- ✅ Normalizes `None` to `{}` before empty check
- ✅ Uses `click.get_text_stream("stdin").isatty()` instead of `sys.stdin.isatty()`
- ✅ Returns `True` on success, `False` on abort
- ✅ Warns in yellow, aborts with red error messages

---

### 2. Updated `import_from()` function (lines 200-221)

**Before:**
```python
def import_from(profile, input_filename):
    ...
    echo("Configuration successfully read from: ", nl=False)
    echo('"%s"' % input_path, fg="cyan")
    confirm_overwrite_config(profile)
    persist_env(env_dict, profile)  # Return value ignored!
```

**After:**
```python
def import_from(profile, input_filename):
    ...
    confirm_overwrite_config(profile)
    if persist_env(env_dict, profile):
        echo("Configuration successfully read from: ", nl=False)
        echo('"%s"' % input_path, fg="cyan")
    else:
        raise click.ClickException(
            "Failed to persist configuration from " + click.style('"%s"' % input_path, fg="red")
        )
```

**Fixes applied:**
- ✅ Moved success message to AFTER persist_env succeeds
- ✅ Checks return value and raises error if persist_env failed

---

### 3. Updated `sandbox()` command (line 266)

**Before:**
```python
persist_env(env_dict, profile)
```

**After:**
```python
if not persist_env(env_dict, profile):
    raise click.ClickException("Failed to save sandbox configuration.")
```

---

### 4. Updated `gcp()` command (line 886)

**Before:**
```python
persist_env({k: v for k, v in env.items() if v}, profile)
```

**After:**
```python
if not persist_env({k: v for k, v in env.items() if v}, profile):
    raise click.ClickException("Failed to save GCP configuration.")
```

---

### 5. Updated `azure()` command (line 844)

**Before:**
```python
persist_env({k: v for k, v in env.items() if v}, profile)
```

**After:**
```python
if not persist_env({k: v for k, v in env.items() if v}, profile):
    raise click.ClickException("Failed to save Azure configuration.")
```

---

### 6. Updated `aws()` command (line 946)

**Before:**
```python
persist_env({k: v for k, v in env.items() if v}, profile)
```

**After:**
```python
if not persist_env({k: v for k, v in env.items() if v}, profile):
    raise click.ClickException("Failed to save AWS configuration.")
```

---

### 7. Updated `kubernetes()` command (line 1008)

**Before:**
```python
persist_env({k: v for k, v in env.items() if v}, profile)
```

**After:**
```python
if not persist_env({k: v for k, v in env.items() if v}, profile):
    raise click.ClickException("Failed to save Kubernetes configuration.")
```

---

## Tests Created

**File:** `test/unit/test_configure_empty_config_guard.py`

**Test Coverage:**

1. ✅ **test_nonempty_config_persisted_without_prompt**
   - Non-empty config should write directly without any prompt

2. ✅ **test_empty_dict_interactive_user_confirms**
   - Empty config + interactive TTY + user confirms → writes empty config, returns True

3. ✅ **test_empty_dict_interactive_user_declines**
   - Empty config + interactive TTY + user declines → aborts, preserves existing config, returns False

4. ✅ **test_empty_dict_non_interactive_auto_abort**
   - Empty config + non-interactive (CI) → auto-aborts without prompt, returns False

5. ✅ **test_none_treated_as_empty**
   - None should be normalized to {} and trigger empty guard

6. ✅ **test_named_profile_path_respected**
   - Named profiles should use separate config files (e.g., config_production.json)

---

## How to Test

### Run the unit tests:
```bash
cd g:\metaflow
python -m pytest test/unit/test_configure_empty_config_guard.py -v
```

### Manual testing (Interactive TTY):
```bash
# This will prompt you to confirm when config is empty
metaflow configure aws

# Decline all prompts to generate empty config
# You should see: "Warning: The configuration to be saved is empty..."
# Then: "Do you want to proceed? [y/N]:"
# Type: N
# Result: "Configuration save aborted. No changes were made."
```

### Manual testing (Non-interactive):
```bash
# This will auto-abort without prompting
echo "" | metaflow configure aws

# Or in CI:
METAFLOW_PROFILE=test metaflow configure aws < /dev/null
# Result: "Configuration save aborted in non-interactive context. No changes were made."
```

---

## Files Modified

| File | Changes | Lines |
|------|---------|-------|
| `metaflow/cmd/configure_cmd.py` | Updated `persist_env()` + 6 call sites (sandbox, import_from, gcp, azure, aws, kubernetes) | +45 / -7 |
| `test/unit/test_configure_empty_config_guard.py` | New comprehensive test suite | +150 (new) |

---

## Edge Cases Handled

✅ **None input** — Normalized to {}  
✅ **Empty dict {} input** — Triggers warning and guard  
✅ **Interactive TTY** — User can confirm or decline  
✅ **Non-interactive (CI/piped)** — Auto-aborts to prevent silent failures  
✅ **Existing config preservation** — If user declines, existing config untouched  
✅ **Return value propagation** — All 6 call sites now check return value  
✅ **Named profiles** — Works with custom profile names  

---

## Testing Strategy

### Unit Tests (via pytest)
- Mock TTY/non-TTY environments
- Mock click.confirm responses
- Verify file system state before/after
- Check return values and error messages

### Integration Testing (recommended)
- Run `metaflow configure aws/gcp/azure/kubernetes` interactively
- Decline all prompts to trigger empty config
- Verify warning is shown and operation aborts

---

## Backwards Compatibility

✅ **Non-breaking:** The function signature remains the same (`persist_env(env_dict, profile)`)  
✅ **Return value is new:** Now returns `True/False` instead of nothing, but all callers updated  
✅ **Behavior changes only for empty configs:** Non-empty configs work exactly as before  

---

## Summary of Fixes to PR #3014

| Issue | Status | Fix |
|-------|--------|-----|
| Callers ignored return value | ✅ Fixed | Updated all 6 call sites to check return value |
| Misleading success in import_from | ✅ Fixed | Moved success message after persist_env |
| None serialization as null | ✅ Fixed | Normalize None to {} before guard |
| TTY detection | ✅ Fixed | Use click.get_text_stream() instead of sys.stdin |
| Brittle teardown | ✅ Fixed | Use proper shutil.rmtree in test tearDown |
| Missing mock setup | ✅ Fixed | Explicit mock.isatty.return_value setup |

---

## Next Steps (Before Merging)

1. **Run the test suite** to ensure all tests pass
2. **Manual testing** in both interactive and non-interactive modes
3. **Check for any other call sites** of persist_env() across the codebase
4. **Review the PR** against the original issue requirements
5. **Get maintainer approval** before submitting

---

## References

- **Issue:** https://github.com/netflix/metaflow/issues/3010
- **Previous PR:** https://github.com/netflix/metaflow/pull/3014
- **Greptile Review:** Identified 6 critical issues with detailed explanations
- **File:** `metaflow/cmd/configure_cmd.py` (primary implementation)

