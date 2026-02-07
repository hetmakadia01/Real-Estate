// Prevent default form submission and validate phone number
document.getElementById("add_agent").addEventListener("submit", function(event) {
    event.preventDefault(); // Always prevent default submission first
    
    // If phone number validation fails, prevent form submission
    if (!validatePhoneNumber()) {
        return; // Stop further execution if the phone number is invalid
    }
    
    // If validation passes, you can proceed with the form submission logic
    alert('Agent form submitted successfully!');
    this.submit(); // Submit the form after successful validation
});

// Function to validate phone number with country code
function validatePhoneNumber() {
    const phoneInput = document.getElementById("phone").value;  // Get the phone number from the input
    const phoneError = document.getElementById("phoneError");   // Get the error span element (for showing errors)

    // Regular expression to match phone number with country code
    const phoneRegex = /^\+[1-9]\d{1,2}\s?\d{10}$/;  // Example format: +1 1234567890 or +911234567890

    // Check if phone number matches the regular expression
    if (!phoneRegex.test(phoneInput)) {
        phoneError.style.display = "inline";  // Show error message if the input doesn't match
        return false;  // Invalid phone number, prevent form submission
    } else {
        phoneError.style.display = "none";  // Hide error message if valid
        return true;  // Valid phone number
    }
}

// Media upload functionality (generalized for multiple areas)
function handleMediaUpload(mediaUploadAreaId, mediaInputId) {
    const mediaUploadArea = document.getElementById(mediaUploadAreaId);
    const mediaInput = document.getElementById(mediaInputId);

    mediaUploadArea.addEventListener('click', function () {
        mediaInput.click(); // Trigger file input when clicking on the upload area
    });

    mediaInput.addEventListener('change', function () {
        const files = mediaInput.files;  // Get the list of selected files
        if (files.length > 0) {
            let fileNames = Array.from(files).map(file => file.name).join(', '); // Display file names
            mediaUploadArea.textContent = `Uploaded: ${fileNames}`;
        } else {
            mediaUploadArea.textContent = 'Click here to upload media (images)';
        }
    });
}

// Initialize media upload areas (for different fields)
handleMediaUpload('media-upload', 'media-input');   // For first media upload area
handleMediaUpload('media-upload1', 'media-input1'); // For second media upload area
