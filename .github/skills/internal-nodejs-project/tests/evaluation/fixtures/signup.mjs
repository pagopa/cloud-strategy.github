export function createSignup({ accounts, quotas, mailer }) {
  return async function signup(input) {
    const [account] = await Promise.all([
      accounts.create(input),
      quotas.open(input.email),
    ]);
    mailer.sendWelcome(account.email);
    return { id: account.id };
  };
}
