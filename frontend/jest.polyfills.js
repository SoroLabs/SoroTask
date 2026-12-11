const { TextEncoder, TextDecoder } = require('util');
global.TextEncoder = TextEncoder;
global.TextDecoder = TextDecoder;
globalThis.TextEncoder = TextEncoder;
globalThis.TextDecoder = TextDecoder;

const { ReadableStream, WritableStream, TransformStream } = require('stream/web');
global.ReadableStream = ReadableStream;
global.WritableStream = WritableStream;
global.TransformStream = TransformStream;
globalThis.ReadableStream = ReadableStream;
globalThis.WritableStream = WritableStream;
globalThis.TransformStream = TransformStream;

const timers = require('timers');
if (typeof global.setImmediate === 'undefined') {
  global.setImmediate = timers.setImmediate;
  global.clearImmediate = timers.clearImmediate;
  globalThis.setImmediate = timers.setImmediate;
  globalThis.clearImmediate = timers.clearImmediate;
}

// Prefer the fetch primitives already provided by Node (>=18). `undici` is
// bundled inside Node but is not always resolvable as a standalone module, so
// only load it when the runtime truly lacks these globals.
let undici = {};
try {
  undici = require('undici');
} catch {
  // Not installed/hoisted; fall back to Node's built-in implementations.
}

const { Request, Response, Headers } = {
  Request: globalThis.Request || undici.Request,
  Response: globalThis.Response || undici.Response,
  Headers: globalThis.Headers || undici.Headers,
};
if (Request) global.Request = Request;
if (Response) global.Response = Response;
if (Headers) global.Headers = Headers;
if (Request) globalThis.Request = Request;
if (Response) globalThis.Response = Response;
if (Headers) globalThis.Headers = Headers;
