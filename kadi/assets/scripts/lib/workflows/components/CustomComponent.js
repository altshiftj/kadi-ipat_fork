/* Copyright 2020 Karlsruhe Institute of Technology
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

import Rete from 'rete';
import CheckboxControl from 'scripts/lib/workflows/controls/CheckboxControl';
import TextControl from 'scripts/lib/workflows/controls/TextControl';
import NumControl from 'scripts/lib/workflows/controls/NumControl';
import Node from 'scripts/lib/workflows/Node.vue';
import {Parameter, Relation} from 'scripts/lib/workflows/ParameterClass';

export default class CustomComponent extends Rete.Component {
  constructor(tool, numSocket, strSocket, flagSocket, depSocket, anyTypeSocket) {
    super(tool.program_name.toString());
    this.componentType = 'ToolNode';
    this.tool = tool;
    this.version = tool.version;
    this.numSocket = numSocket;
    this.strSocket = strSocket;
    this.flagSocket = flagSocket;
    this.depSocket = depSocket;
    this.anyTypeSocket = anyTypeSocket;
    this.data.component = Node;
    this.Parameters = [];
    this.Relations = [];
    for (let i = 0; i < this.tool.parameters.length; i++) {
      this.Parameters.push(new Parameter(this.tool.parameters[i]));
    }
    // Relations between parameters
    for (let i = 0; i < this.tool.parameters.length; i++) {
      if (this.Parameters[i].relations) {
        let k = 0; // Index to go through all the chars in relations
        let rel = 1; // Parameter for the type of relation
        do {
          let p2 = null;
          if (this.Parameters[i].relations[k] === '!') {
            rel = 0; // Incompatible
          } else {
            for (let j = 0; j < this.tool.parameters.length; j++) {
              if (j !== i && this.Parameters[j].char === this.Parameters[i].relations[k]) {
                p2 = this.Parameters[j];
              }
            }
            this.Relations.push(new Relation(this.Parameters[i], p2, rel));
            rel = 1; // Required
          }
          k++;
        }
        while (k < this.Parameters[i].relations.length); // It counts the number of characters
      }
    }
  }

  builder(node) {
    const stdout = new Rete.Output('stdoutput', 'stdout', this.anyTypeSocket);
    const outdep = new Rete.Output('OutDep', 'Dependents', this.depSocket);
    const inpdep = new Rete.Input('InpDep', 'Dependencies', this.depSocket);
    const stdinp = new Rete.Input('stdinput', 'stdin', this.anyTypeSocket);

    node.nodeDescription = this.tool.description;
    node.componentType = this.componentType;
    node.version = this.version;
    node.relations = this.Relations;

    node.addInput(inpdep);
    inpdep.param = '';

    for (let i = 0; i < this.tool.parameters.length; i++) {
      if ((this.Parameters[i].type === 'long') || (this.Parameters[i].type === 'real')) {
        const inpNum = new Rete.Input(`input${i}`, `num: ${this.Parameters[i].name}`, this.numSocket);
        inpNum.param = this.Parameters[i];
        inpNum.param.portId = `input${i}`;
        inpNum.message = '';
        for (let relation = 0; relation < this.Relations.length; relation++) {
          if (this.Relations[relation].paramLeft.char === this.Parameters[i].char) {
            if (inpNum.message) {
              inpNum.message += ' ';
            }
            inpNum.message += this.Relations[relation].message;
          }
        }
        inpNum.addControl(new NumControl(this.editor, `input${i}`, this.Parameters[i].default));
        node.addInput(inpNum);
      } else if (this.Parameters[i].type === 'flag') {
        const inpBool = new Rete.Input(`input${i}`, `bool: ${this.Parameters[i].name}`, this.flagSocket);
        inpBool.param = this.Parameters[i];
        inpBool.param.portId = `input${i}`;
        inpBool.message = '';
        for (let relation = 0; relation < this.Relations.length; relation++) {
          if (this.Relations[relation].paramLeft.char === this.Parameters[i].char) {
            if (inpBool.message) {
              inpBool.message += ' ';
            }
            inpBool.message += this.Relations[relation].message;
          }
        }
        inpBool.addControl(new CheckboxControl(this.editor, `input${i}`, this.Parameters[i].default));
        node.addInput(inpBool);
      } else {
        const inpStr = new Rete.Input(`input${i}`, `str: ${this.Parameters[i].name}`, this.strSocket);
        inpStr.param = this.Parameters[i];
        inpStr.param.portId = `input${i}`;
        inpStr.message = '';
        for (let relation = 0; relation < this.Relations.length; relation++) {
          if (this.Relations[relation].paramLeft.char === this.Parameters[i].char) {
            if (inpStr.message) {
              inpStr.message += ' ';
            }
            inpStr.message += this.Relations[relation].message;
          }
        }
        inpStr.addControl(new TextControl(this.editor, `input${i}`, this.Parameters[i].default));
        node.addInput(inpStr);
      }
    }
    node.addInput(stdinp);
    stdinp.param = '';

    return node
      .addOutput(outdep)
      .addOutput(stdout);
  }

  // eslint-disable-next-line no-unused-vars
  worker(node, inputs, outputs) {
    const iterator = this.editor.nodes.find((n) => n.id === node.id).inputs.keys();
    // Moving data between controls that are connected to each other
    iterator.next(); // The first element is always Dependencies that has no control or data
    for (let i = 0; i < this.tool.parameters.length; i++) {
      const oldPortIn = this.editor.nodes.find((n) => n.id === node.id).inputs.get(iterator.next().value);
      const inputKey = `input${i}`;
      if (inputs[inputKey].length > 0) {
        node.data[inputKey] = inputs[inputKey][0];
        oldPortIn.control.setValue(inputs[inputKey][0]);
      }
    }
  }
}
