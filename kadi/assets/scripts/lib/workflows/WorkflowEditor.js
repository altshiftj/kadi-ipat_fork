/* Copyright 2020 Karlsruhe Institute of Technology
 *
 * Licensed under the Apache License, Version 2.0 (the 'License');
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an 'AS IS' BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License. */

 import Rete from 'rete';
 import 'styles/workflows/workflow-editor.scss';


 export default class WorkflowEditor extends Rete.NodeEditor {
  constructor(name, container) {
    super(name, container);
  }
  async fromJSONrete(data) {
    return super.fromJSON(data);
  }
  async fromJSON(data) {

    let convertedData = {
      id: data.id,
      nodes: {}
    };

    for (let index = 0; index < data.nodes.length; index++) {
      convertedData.nodes[index] = {
        id: index,
        data: {},
        inputs: {},
        outputs: {},
        position: data.nodes[index].position,
        name:
         data.nodes[index].model.name === 'ToolNode' ? data.nodes[index].model.tool.name : data.nodes[index].model.name
      };
      let currentNode = convertedData.nodes[index];
        // The node type can only be derived using the node's name
        // as other information are not given within the used format
      if (data.nodes[index].model.name === 'UserInputText') {
        currentNode['name'] = 'UserInput: Text';
        currentNode.inputs = {
          InpDep: { connections: [] },
          prompt_text: { connections: [] },
          default_value: { connections: [] }
        };
        currentNode.outputs = {
          OutDep: { connections: [] },
          value: { connections: [] }
        };
      } else if (data.nodes[index].model.name === 'UserInputCropImages') {
        currentNode['name'] = 'UserInput: Crop Images';
        currentNode.inputs = {
          InpDep: { connections: [] },
          prompt_text: { connections: [] },
          image_path: { connections: [] }
        };
        currentNode.outputs = {
          OutDep: { connections: [] },
          cropinfo: { connections: [] }
        };
      } else if (data.nodes[index].model.name === 'UserInputFile') {
        currentNode['name'] = 'UserInput: File';
        currentNode.inputs = {
          InpDep: { connections: [] },
          prompt_text: { connections: [] }
        };
        currentNode.outputs = {
          OutDep: { connections: [] },
          value: { connections: [] }
        };
      }
      if (data.nodes[index].model.name === 'String') {
        currentNode.inputs = {};
        currentNode.outputs = {
          str: { connections: [] }
        };

        currentNode.data = {
          str: data.nodes[index].model.value
        };
      } else if (data.nodes[index].model.name === 'Float' || data.nodes[index].model.name === 'Number') {
        currentNode.inputs = {};
        currentNode.outputs = {
          num: { connections: [] }
        };

        currentNode.data = {
          num: data.nodes[index].model.value
        };
      } else if (data.nodes[index].model.name === 'Boolean' || data.nodes[index].model.name === 'Bool') {
        currentNode.inputs = {};
        currentNode.outputs = {
          flag: { connections: [] }
        };

        currentNode.data = {
          flag: data.nodes[index].model.value
        };
      }

      if (data.nodes[index].model.name === 'FileOutput') {
        currentNode.name = 'File Output';
        currentNode.inputs = {
          InpDep: { connections: [] },
          path: { connections: [] },
          outputFilePath: { connections: [] },
          createShortcut: { connections: [] },
          stdinput: { connections: [] }
        };
        currentNode.outputs = {
          OutDep: { connections: [] },
          stdoutput: { connections: [] }
        };
      } else if (data.nodes[index].model.name === 'FileInput') {
        currentNode.name = 'File Input';
        currentNode.inputs = {
          InpDep: { connections: [] },
          path: { connections: [] }
        };
        currentNode.outputs = {
          OutDep: { connections: [] },
          stdoutput: { connections: [] }
        };
      }

      if (data.nodes[index].model.name === 'ToolNode') {
        currentNode.inputs['InpDep'] = { connections: [] };
        currentNode.outputs['OutDep'] = { connections: [] };

        // Iterate through the ports and add the corresponding inputs and outputs
        let inputs = 0;
        let outputs = 0;
        for (let portIndex = 0; portIndex < data.nodes[index].model.tool.ports.length; portIndex++) {
          let currentPort = data.nodes[index].model.tool.ports[portIndex];
          if (
            currentPort.port_direction === 'in' &&
            currentPort.name != 'stdin' &&
            currentPort.name != 'Dependencies'
          ) {
            currentNode.inputs['input' + inputs] = {
              connections: []
            };

            if (currentPort.type === 'flag') {
              currentNode.data['input' + inputs] = currentPort.value;
            }
            if (currentPort.required || currentPort.default_value != currentPort.value) {
              currentNode.data['input' + inputs] = currentPort.value;
            }
            inputs++;
          } else if (
            currentPort.port_direction === 'out' &&
            currentPort.name != 'stdout' &&
            currentPort.name != 'Dependents'
          ) {
            currentNode.outputs['output' + outputs] = {
              connections: []
            };
            if (currentPort.required || currentPort.default_value != currentPort.value) {
              currentNode.data['output' + outputs] = currentPort.value;
            }
            outputs++;
          }
        }
        currentNode.inputs['stdinput'] = { connections: [] };
        currentNode.outputs['stdoutput'] = { connections: [] };
      }

      // All data needs to be added to the node
      if (data.nodes[index].model.name != 'ToolNode') {
        for (let dat in data.nodes[index].model) {
          if (dat != 'name' && dat != 'stdinput' && dat != 'value' &&
          data.nodes[index].model[dat] != '') {
            currentNode.data[dat] = data.nodes[index].model[dat];
          }
        }
      }
    }

    // Include all connections

    for (let connectionIndex = 0; connectionIndex < data.connections.length; connectionIndex++) {
      let currentConnection = data.connections[connectionIndex];
      let inId = currentConnection.in_id; //id of the input node
      let inIndex = currentConnection.in_index; //index of the used port
      let outId = currentConnection.out_id; //id if the output node
      let outIndex = currentConnection.out_index; //index of the used port
      let counter = 0;
      let inNode = null;
      let outNode = null;
      // Another loop to find the corresponding in/output node:
      for (let node in data.nodes) {
        if (data.nodes[node].id === inId) {
          inNode = counter;
        }
        if (data.nodes[node].id === outId) {
          outNode = counter;
        }
        counter++;
      }

      // At this point the input and output nodes used in the connection are known
      let inputName = Object.keys(convertedData.nodes[inNode].inputs)[inIndex];
      let outputName = Object.keys(convertedData.nodes[outNode].outputs)[outIndex];

      let nodeInput = {
        node: outNode,
        output: outputName,
        data: {}
      };
      convertedData.nodes[inNode].inputs[inputName].connections.push(nodeInput);

      let nodeOutput = {
        node: inNode,
        input: inputName,
        data: {}
      };
      convertedData.nodes[outNode].outputs[outputName].connections.push(nodeOutput);
    }
    return super.fromJSON(convertedData);
  }
  toJSONrete() {
    return super.toJSON();
  }
  toJSON() {
    let transformedData = {
      id: editor.id,
      connections: [],
      nodes: []
    };
    for (let i = 0; i < editor.nodes.length; i++) {
      let oldNode = editor.nodes[i];
      let newNode = {};
      newNode['id'] = oldNode.id;
      newNode['model'] = {};
      // SourceNodes
      if (oldNode.componentType === 'SourceNode') {
        newNode.model['name'] = oldNode.name;
        newNode.model['value'] = oldNode.data.str || oldNode.data.num || oldNode.data.flag;
      }
      // ToolNodes
      else if (oldNode.componentType === 'ToolNode') {
        newNode.model['name'] = oldNode.componentType;
        newNode.model['tool'] = {};
        newNode.model.tool['name'] = oldNode.name;
        newNode.model.tool['description'] = oldNode.nodeDescription;
        newNode.model.tool['path'] = oldNode.name; // TOFIX with the path of the local installation of the tool
        newNode.model.tool['version'] = oldNode.version;
        newNode.model.tool['ports'] = [];
        // Input Ports
        let iterator = oldNode.inputs.keys();
        for (let j = 0; j < oldNode.inputs.size; j++) {
          let newPort = {};
          const oldPortIn = oldNode.inputs.get(iterator.next().value);
          newPort['name'] = oldPortIn.param === '' ? oldPortIn.name : oldPortIn.param.name;
          newPort['shortName'] = oldPortIn.param['char'] || '';
          newPort['description'] = oldPortIn.param['description'];
          newPort['port_direction'] = 'in';
          newPort['port_index'] = j;
          newPort['required'] = oldPortIn.param['required'] || false;

          if (newPort['name'] === 'Dependencies') {
            newPort['type'] = 'dependency';
          } else if (newPort['name'] === 'stdin'){
            newPort['type'] = 'pipe';
          } else {
            newPort['type'] = oldPortIn.param['type'];
          }

          newPort['default_value'] = oldPortIn.param['default'] || null;
          const oldPortkey = oldPortIn.key;
          newPort['value'] = oldNode.data[oldPortkey] || newPort['default_value'];
          newNode.model.tool['ports'].push(newPort);
        }
        // Output ports
        iterator = oldNode.outputs.keys();
        for (let j = 0; j < oldNode.outputs.size; j++) {
          let newPort = {};
          const oldPortOut = oldNode.outputs.get(iterator.next().value);
          newPort['name'] = oldPortOut.name;
          newPort['shortName'] = '';
          newPort['port_direction'] = 'out';
          newPort['port_index'] = j;
          newPort['required'] = false;
          newPort['type'] =
            newPort['name'] === 'Dependents' ? 'dependency' : (newPort['name'] === 'stdout' ? 'pipe' : '');
          newPort['value'] = null;
          newNode.model.tool['ports'].push(newPort);
        }
      }
      // Prompt and InputOutput Nodes
      else if (oldNode.componentType === 'PromptNode' || oldNode.componentType === 'InputOutput') {
        newNode.model['name'] = oldNode.model_name;
        let iterator = oldNode.inputs.keys();
        iterator.next(); // Dependencies are not saved
        for (let j = 1; j < oldNode.inputs.size; j++) {
          const inp = oldNode.inputs.get(iterator.next().value).key;
          newNode.model[inp] = oldNode.data[inp] || '';
        }
      }
      newNode['position'] = oldNode.position;
      transformedData['nodes'].push(newNode);
      // Connections
      let iteratorConnections = oldNode.outputs.keys();
      for (let outputIndex = 0; outputIndex < oldNode.outputs.size; outputIndex++) {
        const oldPortOut = oldNode.outputs.get(iteratorConnections.next().value);
        for (let connectionIndex = 0; connectionIndex < oldPortOut.connections.length; connectionIndex++) {
          let newConnection = {};
          newConnection['in_id'] = oldPortOut.connections[connectionIndex].input.node.id;
          newConnection['in_key'] = oldPortOut.connections[connectionIndex].input.key;
          const Connectionkeys_array = [...oldPortOut.connections[connectionIndex].input.node.inputs.keys()];
          const equalKey = (element) => element === newConnection['in_key'];
          newConnection['in_index'] = Connectionkeys_array.findIndex(equalKey);
          newConnection['out_id'] = oldNode.id;
          newConnection['out_index'] = outputIndex;
          newConnection['out_key'] = oldPortOut.key;
          transformedData['connections'].push(newConnection);
        }
      }
    }
    return transformedData;
  }
}
