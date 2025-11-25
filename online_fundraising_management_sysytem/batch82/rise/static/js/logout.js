        function showLogoutModal(event) {
            if (event) event.preventDefault(); 
            document.getElementById('logoutModal').style.display = 'flex';
        }

        function hideLogoutModal() {
            document.getElementById('logoutModal').style.display = 'none';
        }