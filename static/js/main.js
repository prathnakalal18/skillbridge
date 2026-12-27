// SkillBridge Global UI Interactions

document.addEventListener("DOMContentLoaded", () => {
  // Enable Bootstrap tooltips across all pages
  document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach((el) => {
    new bootstrap.Tooltip(el);
  });

  // Mobile sidebar drawer toggle
  const sidebar = document.getElementById("sbSidebar");
  const backdrop = document.getElementById("sbBackdrop");
  const toggleBtn = document.getElementById("sbSidebarToggle");

  if (toggleBtn && sidebar && backdrop) {
    const closeSidebar = () => {
      sidebar.classList.remove("open");
      backdrop.classList.remove("show");
    };
    toggleBtn.addEventListener("click", () => {
      sidebar.classList.toggle("open");
      backdrop.classList.toggle("show");
    });
    backdrop.addEventListener("click", closeSidebar);
  }

  // Confirmation dialogs for destructive actions
  document.querySelectorAll("[data-confirm]").forEach((el) => {
    el.addEventListener("submit", (e) => {
      const msg = el.getAttribute("data-confirm");
      if (msg && !window.confirm(msg)) {
        e.preventDefault();
      }
    });
  });

  // Loading overlay for analysis/upload forms
  const overlay = document.getElementById("sbLoadingOverlay");
  const overlayMsg = document.getElementById("sbLoadingMessage");
  document.querySelectorAll("form[data-loading]").forEach((form) => {
    form.addEventListener("submit", () => {
      if (!form.checkValidity()) return;
      if (overlay) {
        if (overlayMsg) {
          overlayMsg.textContent = form.getAttribute("data-loading") || "Processing with AI engine...";
        }
        overlay.classList.add("active");
      }
    });
  });

  // Drag & Drop Resume Upload Enhancement
  const dropzone = document.getElementById("resumeDropzone");
  const fileInput = document.getElementById("resumeFileInput");
  const fileInfo = document.getElementById("selectedFileInfo");
  const fileNameEl = document.getElementById("selectedFileName");
  const fileSizeEl = document.getElementById("selectedFileSize");
  const fileStatusEl = document.getElementById("selectedFileStatus");
  const clearBtn = document.getElementById("clearFileBtn");
  const analyzeBtn = document.getElementById("uploadSubmitBtn");

  if (dropzone && fileInput) {
    const allowedExt = ["pdf", "docx"];
    const maxBytes = 10 * 1024 * 1024;

    const updateFileUI = (file) => {
      if (!file) {
        fileInfo?.classList.add("d-none");
        if (analyzeBtn) analyzeBtn.disabled = true;
        return;
      }
      const ext = file.name.split(".").pop().toLowerCase();
      const sizeKB = (file.size / 1024).toFixed(1);
      fileInfo?.classList.remove("d-none");
      if (fileNameEl) fileNameEl.textContent = file.name;
      if (fileSizeEl) fileSizeEl.textContent = sizeKB > 1024 ? `${(sizeKB / 1024).toFixed(2)} MB` : `${sizeKB} KB`;

      if (!allowedExt.includes(ext)) {
        if (fileStatusEl) {
          fileStatusEl.className = "badge bg-danger-subtle text-danger";
          fileStatusEl.textContent = "Invalid format (PDF/DOCX only)";
        }
        if (analyzeBtn) analyzeBtn.disabled = true;
        return;
      }
      if (file.size > maxBytes) {
        if (fileStatusEl) {
          fileStatusEl.className = "badge bg-danger-subtle text-danger";
          fileStatusEl.textContent = "Exceeds 10 MB limit";
        }
        if (analyzeBtn) analyzeBtn.disabled = true;
        return;
      }
      if (fileStatusEl) {
        fileStatusEl.className = "badge bg-success-subtle text-success";
        fileStatusEl.textContent = "Ready to analyze";
      }
      if (analyzeBtn) analyzeBtn.disabled = false;
    };

    dropzone.addEventListener("click", (e) => {
      if (e.target.closest("#clearFileBtn")) return;
      fileInput.click();
    });

    fileInput.addEventListener("change", () => {
      updateFileUI(fileInput.files[0]);
    });

    ["dragenter", "dragover"].forEach((evt) => {
      dropzone.addEventListener(evt, (e) => {
        e.preventDefault();
        dropzone.classList.add("dragover");
      });
    });

    ["dragleave", "drop"].forEach((evt) => {
      dropzone.addEventListener(evt, (e) => {
        e.preventDefault();
        dropzone.classList.remove("dragover");
      });
    });

    dropzone.addEventListener("drop", (e) => {
      const files = e.dataTransfer?.files;
      if (files && files.length > 0) {
        fileInput.files = files;
        updateFileUI(files[0]);
      }
    });

    if (clearBtn) {
      clearBtn.addEventListener("click", () => {
        fileInput.value = "";
        updateFileUI(null);
      });
    }
  }

  // Job analysis mode switch (Role vs Paste JD)
  const modeRole = document.getElementById("modeRole");
  const modePaste = document.getElementById("modePaste");
  const roleSection = document.getElementById("roleModeSection");
  const pasteSection = document.getElementById("pasteModeSection");

  if (modeRole && modePaste && roleSection && pasteSection) {
    const syncMode = () => {
      const isRole = modeRole.checked;
      roleSection.classList.toggle("d-none", !isRole);
      pasteSection.classList.toggle("d-none", isRole);
      const roleSelect = document.getElementById("jobRoleSelect");
      const titleInput = document.getElementById("jobTitleInput");
      if (roleSelect) roleSelect.required = isRole;
      if (titleInput) titleInput.required = !isRole;
    };
    modeRole.addEventListener("change", syncMode);
    modePaste.addEventListener("change", syncMode);
    syncMode();
  }
});
