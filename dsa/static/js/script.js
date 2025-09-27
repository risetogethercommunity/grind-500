document.addEventListener("DOMContentLoaded", function() {

  const tabButtons = document.querySelectorAll(".tab-button");

  // This function is kept for future use. 
  // To make this work, you would need to use AJAX (e.g., fetch API)
  // to get data from a Django API endpoint for each tab.
  function updateLeaderboard(type) {
    console.log(`Switching to ${type} view.`);
    // In the future, you would add an AJAX call here to fetch
    // and replace the leaderboard table content.
  }

  // Add click event for tabs
  tabButtons.forEach((button) => {
    button.addEventListener("click", () => {
      // remove active from all
      tabButtons.forEach(btn => btn.classList.remove("active"));
      // add active to clicked
      button.classList.add("active");

      const type = button.textContent.toLowerCase();
      
      // For now, this just logs to the console.
      // The page will not visually change until AJAX is implemented.
      updateLeaderboard(type);
    });
  });

});