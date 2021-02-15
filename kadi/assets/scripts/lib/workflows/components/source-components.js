/* Copyright 2021 Karlsruhe Institute of Technology
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License. */

import {sockets, BuiltinComponent} from 'core';
import CheckboxControl from 'scripts/lib/workflows/controls/checkbox-control';
import FloatControl from 'scripts/lib/workflows/controls/float-control';
import IntControl from 'scripts/lib/workflows/controls/int-control';
import TextControl from 'scripts/lib/workflows/controls/text-control';

const type = 'source';
const outputKey = 'out';
const controlKey = 'value';

const string = new BuiltinComponent(
  'String',
  type,
  [],
  [{key: outputKey, title: 'String', socket: sockets.str, multi: true}],
  [{key: controlKey, widget: TextControl}],
);

const integer = new BuiltinComponent(
  'Integer',
  type,
  [],
  [{key: outputKey, title: 'Integer', socket: sockets.int, multi: true}],
  [{key: controlKey, widget: IntControl}],
);

const float = new BuiltinComponent(
  'Float',
  type,
  [],
  [{key: outputKey, title: 'Float', socket: sockets.float, multi: true}],
  [{key: controlKey, widget: FloatControl}],
);

const boolean = new BuiltinComponent(
  'Boolean',
  type,
  [],
  [{key: outputKey, title: 'Boolean', socket: sockets.bool, multi: true}],
  [{key: controlKey, widget: CheckboxControl}],
);

export default [string, integer, float, boolean];
