
document.querySelectorAll('.save-beds').forEach(button => {

    button.addEventListener('click', function () {

        let row = button.closest('tr');
        let pk = row.dataset.pk;
        let beds = row.querySelector('.beds-input').value;
        let csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;

        fetch(`/pgs/${pk}/beds/`, {
            method: 'POST',

            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },

            body: JSON.stringify({
                available_beds: Number(beds)
            })
        })

        .then(response => {
            return response.json().then(data => ({
                ok: response.ok,
                data: data
            }));
        })

        .then(result => {

            let msg = document.getElementById('msg');

            if (result.ok) {

                row.querySelector('.beds-cell').innerText = result.data.available_beds;

                msg.style.color = 'green';
                msg.innerText = 'Beds updated for ' + result.data.name;

            } else {

                msg.style.color = 'red';
                msg.innerText = result.data.error;

            }

            msg.style.display = 'block';

            setTimeout(function () {
                msg.style.display = 'none';
            }, 3000);

        })

        .catch(error => {
            let msg = document.getElementById('msg');
            msg.style.color = 'red';
            msg.innerText = 'Something went wrong';
            msg.style.display = 'block';
        });

    });

});
