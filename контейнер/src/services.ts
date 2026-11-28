export class Logger {
  log(msg: string) {
    console.log('[LOG]', msg);
  }
}

export class UserRepository {
  constructor(private logger: Logger) {}

  findById(id: number) {
    this.logger.log(`Ищу пользователя ${id}`);
    return { id, name: 'Алиса' };
  }
}

export class UserService {
  constructor(private repo: UserRepository) {}

  getUser(id: number) {
    return this.repo.findById(id);
  }
}