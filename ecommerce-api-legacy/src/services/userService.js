function createUserService({ users }) {
    async function deleteUser(id) {
        await users.deleteById(id);
    }

    return { deleteUser };
}

module.exports = { createUserService };
