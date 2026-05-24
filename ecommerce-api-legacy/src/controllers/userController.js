function createUserController({ userService }) {
    return {
        async deleteUser(req, res, next) {
            try {
                await userService.deleteUser(req.params.id);
                res.status(204).send();
            } catch (e) {
                next(e);
            }
        },
    };
}

module.exports = { createUserController };
