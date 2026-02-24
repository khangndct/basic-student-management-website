server = 'http://127.0.0.1:8000'

function validate(data) {
    for (const value of Object.values(data)) {
        if (value == '')
            return false
    }
    return true
}

formPost = document.getElementById('form-post')
formPost.addEventListener('submit', async (event) => {
    event.preventDefault();

    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData);
    formPost.reset()
    if (validate(data) == false) 
        alert('The input should not be empty')
    else {
        await fetch(server, {
            method: 'POST',
            body: JSON.stringify(data)
        })
        .then(response => {
            if (response.ok)
                alert('Submit successfully.')
            else if (response.status == 400)
                alert('This id has been used!')
            else
                alert('The server is having problem, please try again later.')
        })
        .catch(err => {
            console.error(`Error while send search request: ${err}`)
        })
    }
});

formSearch = document.getElementById('form-search')
resultArea = document.getElementById('result-area')
formSearch.addEventListener('submit', async (event) => {
    event.preventDefault();
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData);
    if (validate(data) == false) 
        alert('The input should not be empty')
    const queryString = `id=${data['id']}`
    const url = `/search?${queryString}`
    await fetch(url, {
        method: 'GET',
        headers: {
            'Accept': 'text/plain'
        }
    })
    .then(async response => {
        if (response.ok) {
            console.log('Request send successfully: ', url)
            const responseData = await response.text();
            resultArea.textContent = responseData
        }
    })
    .catch(err => {
        console.error('Error while send search request:', err)
    })
});

