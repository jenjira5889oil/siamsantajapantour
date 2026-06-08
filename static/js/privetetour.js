function toggleCustomTourForm() {
    const form = document.getElementById("customTourForm");
    form.style.display = form.style.display === "none" ? "block" : "none";
  }

  function toggleDetails(header) {
    const item = header.parentElement;
    item.classList.toggle('active');
  }


function handleTravelDaysChange(select) {
    const customInput = document.getElementById('custom_days_input');
    const hiddenInput = document.getElementById('travel_days_hidden');

    if (select.value === 'other') {
        customInput.style.display = 'block';
        hiddenInput.value = ''; // clear value
    } else {
        customInput.style.display = 'none';
        hiddenInput.value = select.value; // set selected value
    }
}

function updateTravelDaysHidden(input) {
    document.getElementById('travel_days_hidden').value = input.value;
}

function toggleOtherDestination() {
    const checkbox = document.getElementById("destination_other_checkbox");
    const inputWrapper = document.getElementById("other_destination_wrapper");
    const inputField = document.getElementById("other_destination_input");
    const hiddenField = document.getElementById("other_destination_hidden");

    if (checkbox.checked) {
        inputWrapper.style.display = "block";
        inputField.addEventListener('input', () => {
            hiddenField.value = inputField.value;
        });
    } else {
        inputWrapper.style.display = "none";
        inputField.value = "";
        hiddenField.value = "";
    }
}