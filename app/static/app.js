var ahm = ahm || {};

ahm.dashboard = (function () {
  const config = {
    checksListUrl: "/api/v1/checks/",
    runChecksUrl: "/api/v1/checks/run",
  };

  const state = {
    allChecks: [],
    activeFilter: "all",
    searchQuery: "",
  };

  const uiSelectors = {};

  function init() {
    cacheSelectors();
    setupUITriggers();
    fetchChecks();
  }

  function cacheSelectors() {
    uiSelectors.moduleDiv = $(".container");
    uiSelectors.totalCount = $("#total-count");
    uiSelectors.healthyCount = $("#healthy-count");
    uiSelectors.unhealthyCount = $("#unhealthy-count");
    uiSelectors.lastUpdated = $("#last-updated");
    uiSelectors.tableBody = $("#checks-table-body");
    uiSelectors.runBtn = $("#run-checks-btn");
    uiSelectors.searchInput = $("#search-input");
    uiSelectors.filterBtns = $(".filter-btn");
  }

  // ── API Calls ──
  function fetchChecks() {
    $.ajax({
      url: config.checksListUrl,
      type: "GET",
      dataType: "json",
      success: function (response) {
        state.allChecks = Array.isArray(response) ? response : [];
        updateSummary();
        renderTable();
      },
      error: function (xhr) {
        renderEmptyRow("Failed to load check results (HTTP " + xhr.status + ").");
      },
    });
  }

  function triggerHealthCheck() {
    uiSelectors.runBtn.prop("disabled", true).text("Running...");

    $.ajax({
      url: config.runChecksUrl,
      type: "POST",
      dataType: "json",
      success: function () {
        fetchChecks();
      },
      error: function (xhr) {
        alert("Failed to run health checks (HTTP " + xhr.status + ").");
      },
      complete: function () {
        uiSelectors.runBtn.prop("disabled", false).text("Run Health Check");
      },
    });
  }

  // ── UI Rendering ──
  function updateSummary() {
    const total = state.allChecks.length;
    const healthy = state.allChecks.filter(function (item) {
      return item.is_healthy;
    }).length;
    const unhealthy = total - healthy;

    uiSelectors.totalCount.text(total);
    uiSelectors.healthyCount.text(healthy);
    uiSelectors.unhealthyCount.text(unhealthy);

    if (total > 0 && state.allChecks[0].checked_at) {
      uiSelectors.lastUpdated.text(formatTimestamp(state.allChecks[0].checked_at));
    }
  }

  function renderTable() {
    const term = state.searchQuery.toLowerCase();

    const filtered = state.allChecks.filter(function (item) {
      const matchesStatus =
        state.activeFilter === "all" ||
        (state.activeFilter === "healthy" && item.is_healthy) ||
        (state.activeFilter === "unhealthy" && !item.is_healthy);

      const matchesSearch =
        !term ||
        (item.name && item.name.toLowerCase().includes(term)) ||
        (item.endpoint && item.endpoint.toLowerCase().includes(term));

      return matchesStatus && matchesSearch;
    });

    if (filtered.length === 0) {
      renderEmptyRow("No matching API records found.");
      return;
    }

    uiSelectors.tableBody.empty();

    $.each(filtered, function (_, item) {
      const $row = $("<tr>");

      const $nameCell = $("<td>").text(item.name || "—");

      const $endpointCell = $("<td>")
        .addClass("endpoint-cell")
        .attr("title", item.endpoint || "")
        .text(item.endpoint || "—");

      const $badge = $("<span>")
        .addClass("badge " + (item.is_healthy ? "healthy" : "unhealthy"))
        .text(item.is_healthy ? "Healthy" : "Unhealthy");
      const $statusCell = $("<td>").append($badge);

      const $codeCell = $("<td>").text(
        item.response_status !== null && item.response_status !== undefined
          ? item.response_status
          : "—"
      );

      const $latencyCell = $("<td>").text(
        item.response_time_ms !== null && item.response_time_ms !== undefined
          ? item.response_time_ms
          : "—"
      );

      const $errorCell = $("<td>").text(item.error || "—");
      if (item.error) {
        $errorCell.addClass("error-cell").attr("title", item.error);
      }

      const $timeCell = $("<td>").text(formatTimestamp(item.checked_at));

      $row.append(
        $nameCell,
        $endpointCell,
        $statusCell,
        $codeCell,
        $latencyCell,
        $errorCell,
        $timeCell
      );

      uiSelectors.tableBody.append($row);
    });
  }

  function renderEmptyRow(message) {
    uiSelectors.tableBody.empty();
    const $cell = $("<td>")
      .attr("colspan", 7)
      .addClass("empty-state")
      .text(message);
    uiSelectors.tableBody.append($("<tr>").append($cell));
  }

  function formatTimestamp(isoString) {
    if (!isoString) return "—";
    const date = new Date(isoString);
    return Number.isNaN(date.getTime()) ? isoString : date.toLocaleString();
  }

  // ── UI Triggers ──
  function setupUITriggers() {
    uiSelectors.moduleDiv.on("click", ".filter-btn", function () {
      const $btn = $(this);
      uiSelectors.filterBtns.removeClass("active");
      $btn.addClass("active");
      state.activeFilter = $btn.data("filter");
      renderTable();
    });

    uiSelectors.moduleDiv.on("input", "#search-input", function () {
      state.searchQuery = $(this).val().trim();
      renderTable();
    });

    uiSelectors.moduleDiv.on("click", "#run-checks-btn", function (e) {
      e.preventDefault();
      triggerHealthCheck();
    });
  }

  return { init: init };
})();

$(document).ready(function () {
  ahm.dashboard.init();
});