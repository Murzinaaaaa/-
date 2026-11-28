import { Container, Lifetime } from './container';
import { Logger, UserRepository, UserService } from './services';

const container = new Container();

container.register('logger', () => new Logger(), Lifetime.Singleton);

container.register('userRepo', (ctx) => {
  const logger = ctx.resolve<Logger>('logger');
  return new UserRepository(logger);
}, Lifetime.Transient);

container.register('userService', (ctx) => {
  const repo = ctx.resolve<UserRepository>('userRepo');
  return new UserService(repo);
}, Lifetime.Scoped);

console.log('=== Singleton ===');
const log1 = container.resolve<Logger>('logger');
const log2 = container.resolve<Logger>('logger');
console.log('Один объект?', log1 === log2);

console.log('\n=== Transient ===');
const repo1 = container.resolve<UserRepository>('userRepo');
const repo2 = container.resolve<UserRepository>('userRepo');
console.log('Разные объекты?', repo1 !== repo2);

console.log('\n=== Scoped ===');
const scope1 = container.createScope();
const scope2 = container.createScope();

const svc1a = scope1.resolve<UserService>('userService');
const svc1b = scope1.resolve<UserService>('userService');
const svc2 = scope2.resolve<UserService>('userService');

console.log('Внутри скоупа — один?', svc1a === svc1b);
console.log('Между скоупами — разные?', svc1a !== svc2);

console.log('\n=== Вызов метода ===');
svc1a.getUser(42);